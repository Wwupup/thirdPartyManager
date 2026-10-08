// Minimal Spout receiver for verifying a SpoutLibrary sender.
// Win32 + WGL (legacy GL 1.1) + SpoutLibrary. No third-party dependencies.
//
// Usage: SpoutReceiver.exe [senderName] [--cpu]
//   With no name, connects to the active sender.
//   --cpu uses ReceiveImage (CPU pixel path); default uses ReceiveTexture (GPU).
//
// The title shows two separate numbers:
//   recv  - true incoming frame rate, read from the sender's published counter
//           (see ../spout_common/FrameCounter.h). "n/a" for a sender that does
//           not publish one. This is not Spout's GetSenderFps(), which falls
//           back to the display refresh rate when Spout frame counting is off.
//   draw  - how fast this receiver's own render/present loop runs, which is
//           normally capped at the display refresh rate.

#include <windows.h>
#include <GL/gl.h>
#include <cstdio>
#include <cstring>

#include <SpoutLibrary/SpoutLibrary.h>

#include "../spout_common/FrameCounter.h"

// Hybrid-GPU drivers read these exported symbols from the process executable
// before the first graphics context is created; this pins the receiver to the
// discrete GPU so its Spout shared texture lives on the same adapter as the
// sender (which exports the same symbols).
extern "C" {
__declspec(dllexport) unsigned long NvOptimusEnablement = 0x00000001;
__declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1;
}

static SPOUTLIBRARY* g_spout = nullptr;
static GLuint g_texture = 0;
static unsigned char* g_pixels = nullptr;
static unsigned int g_texW = 0, g_texH = 0;
static bool g_useCpu = false;
static bool g_running = true;

// Attached to the sender's published frame counter to measure the true
// incoming frame rate. g_counterSender records which sender we attached to so
// we re-attach if the connection moves to a different sender.
static spouttest::FrameCounterMap g_senderCounter;
static char g_counterSender[256] = {0};
static long g_lastSenderFrames = 0;
static bool g_counterPrimed = false;

static LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    switch (msg) {
    case WM_CLOSE:
    case WM_DESTROY:
        g_running = false;
        PostQuitMessage(0);
        return 0;
    case WM_KEYDOWN:
        if (wp == VK_ESCAPE) {
            g_running = false;
            PostQuitMessage(0);
            return 0;
        }
        break;
    }
    return DefWindowProcA(hwnd, msg, wp, lp);
}

// Allocate the receiving GL texture (used by both paths) and, for the CPU
// path, the pixel buffer that ReceiveImage writes into.
static void ensure_buffers(unsigned int w, unsigned int h) {
    if (w == 0 || h == 0) return;
    if (g_texture == 0) glGenTextures(1, &g_texture);
    glBindTexture(GL_TEXTURE_2D, g_texture);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    if (w != g_texW || h != g_texH) {
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
        g_texW = w;
        g_texH = h;
        if (g_useCpu) {
            delete[] g_pixels;
            g_pixels = new unsigned char[(size_t)w * h * 4];
            std::memset(g_pixels, 0, (size_t)w * h * 4);
        }
    }
}

int main(int argc, char** argv) {
    // [senderName] [--cpu]
    const char* targetName = nullptr;
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--cpu") == 0) g_useCpu = true;
        else targetName = argv[i];
    }

    // 1. Window hosting the GL context.
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc = {};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hinst;
    wc.lpszClassName = "SpoutReceiver";
    wc.hCursor = LoadCursorA(nullptr, IDC_ARROW);
    RegisterClassA(&wc);

    const int winW = 960, winH = 540;
    RECT rc = {0, 0, winW, winH};
    AdjustWindowRect(&rc, WS_OVERLAPPEDWINDOW, FALSE);
    HWND hwnd = CreateWindowA("SpoutReceiver", "Spout Receiver",
        WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT,
        rc.right - rc.left, rc.bottom - rc.top,
        nullptr, nullptr, hinst, nullptr);
    if (!hwnd) { printf("CreateWindow failed\n"); return 1; }
    ShowWindow(hwnd, SW_SHOW);

    // 2. Legacy WGL context.
    HDC hdc = GetDC(hwnd);
    PIXELFORMATDESCRIPTOR pfd = {};
    pfd.nSize = sizeof(pfd);
    pfd.nVersion = 1;
    pfd.dwFlags = PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER;
    pfd.iPixelType = PFD_TYPE_RGBA;
    pfd.cColorBits = 32;
    pfd.cDepthBits = 24;
    pfd.cStencilBits = 8;
    pfd.iLayerType = PFD_MAIN_PLANE;
    int pf = ChoosePixelFormat(hdc, &pfd);
    SetPixelFormat(hdc, pf, &pfd);
    HGLRC hglrc = wglCreateContext(hdc);
    wglMakeCurrent(hdc, hglrc);

    // 3. Spout library + list current senders.
    g_spout = GetSpout();
    if (!g_spout) { printf("GetSpout() returned null\n"); return 1; }

    printf("Receive path: %s\n",
           g_useCpu ? "CPU (ReceiveImage)" : "GPU (ReceiveTexture)");

    int count = g_spout->GetSenderCount();
    printf("Found %d sender(s):\n", count);
    for (int i = 0; i < count; ++i) {
        char name[256] = {0};
        if (g_spout->GetSender(i, name, 256)) printf("  [%d] %s\n", i, name);
    }

    if (targetName) {
        g_spout->SetReceiverName(targetName);
        printf("Waiting for sender \"%s\"...\n", targetName);
    } else {
        printf("Active-sender mode (run a sender, or pass a name).\n");
    }

    // 4. Main loop. ReceiveTexture/ReceiveImage auto-connect internally.
    unsigned int frames = 0;
    DWORD t0 = GetTickCount();

    while (g_running) {
        MSG msg;
        while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) g_running = false;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }

        bool got;
        if (g_useCpu) {
            // CPU path: read pixels into RAM, then upload to the GL texture.
            got = g_spout->ReceiveImage(g_pixels, GL_RGBA, false);
            if (got && g_pixels != nullptr && g_texW > 0) {
                glBindTexture(GL_TEXTURE_2D, g_texture);
                glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, g_texW, g_texH,
                                GL_RGBA, GL_UNSIGNED_BYTE, g_pixels);
            }
        } else {
            // GPU path: copy the sender shared texture straight into the GL texture.
            got = g_spout->ReceiveTexture(g_texture, GL_TEXTURE_2D, false, 0);
        }

        // Sender appeared or changed size -> (re)allocate buffers.
        if (g_spout->IsUpdated()) {
            unsigned int nw = g_spout->GetSenderWidth();
            unsigned int nh = g_spout->GetSenderHeight();
            ensure_buffers(nw, nh);
            printf("Connected/updated: \"%s\" %ux%u | path=%s | "
                   "senderCPU=%d senderGLDX=%d\n",
                   g_spout->GetSenderName(), nw, nh,
                   g_useCpu ? "CPU" : "GPU",
                   (int)g_spout->GetSenderCPU(),
                   (int)g_spout->GetSenderGLDX());
        }

        // Display.
        glViewport(0, 0, winW, winH);
        glClearColor(0.05f, 0.05f, 0.05f, 1.0f);
        glClear(GL_COLOR_BUFFER_BIT);
        if (got && g_texture != 0 && g_texW > 0) {
            glMatrixMode(GL_PROJECTION);
            glLoadIdentity();
            glOrtho(0, 1, 0, 1, -1, 1);
            glMatrixMode(GL_MODELVIEW);
            glLoadIdentity();
            glEnable(GL_TEXTURE_2D);
            glBindTexture(GL_TEXTURE_2D, g_texture);
            glColor4f(1.0f, 1.0f, 1.0f, 1.0f);
            glBegin(GL_QUADS);
            glTexCoord2f(0, 0); glVertex2f(0, 0);
            glTexCoord2f(1, 0); glVertex2f(1, 0);
            glTexCoord2f(1, 1); glVertex2f(1, 1);
            glTexCoord2f(0, 1); glVertex2f(0, 1);
            glEnd();
        }
        SwapBuffers(hdc);

        ++frames; // local draw/present iterations - not the number of frames received
        DWORD now = GetTickCount();
        if (now - t0 >= 1000) {
            const double elapsed = (double)(now - t0);
            const double drawFps = frames * 1000.0 / elapsed;

            // Attach to (or re-attach for) the connected sender's frame counter.
            // Tried once a second: cheap, and picks up a sender that starts or
            // restarts after us. A third-party sender has no counter, so recv
            // stays "n/a" instead of showing a fabricated number.
            if (g_spout->IsConnected()) {
                const char* sname = g_spout->GetSenderName();
                if (sname && *sname && std::strcmp(sname, g_counterSender) != 0) {
                    if (g_senderCounter.Open(sname)) {
                        std::strncpy(g_counterSender, sname, sizeof(g_counterSender) - 1);
                        g_counterSender[sizeof(g_counterSender) - 1] = 0;
                        g_lastSenderFrames = g_senderCounter.Frames();
                        g_counterPrimed = false;
                        printf("Frame counter attached to \"%s\"\n", sname);
                    }
                }
            }

            // True incoming frame rate: how far the sender's published count
            // advanced over the last second. Independent of how fast this loop
            // draws, so it stays correct when the sender outruns the display.
            long totalFrames = 0;
            double recvFps = -1.0;
            char recvText[64];
            if (g_senderCounter.valid()) {
                totalFrames = g_senderCounter.Frames();
                if (g_counterPrimed && totalFrames >= g_lastSenderFrames)
                    recvFps = (totalFrames - g_lastSenderFrames) * 1000.0 / elapsed;
                g_lastSenderFrames = totalFrames; // also absorbs a sender restart (count reset)
                g_counterPrimed = true;
                if (recvFps >= 0.0)
                    _snprintf_s(recvText, sizeof(recvText), _TRUNCATE,
                                "recv %.0f fps (%ld)", recvFps, totalFrames);
                else
                    _snprintf_s(recvText, sizeof(recvText), _TRUNCATE,
                                "recv -- fps (%ld)", totalFrames);
            } else {
                _snprintf_s(recvText, sizeof(recvText), _TRUNCATE, "recv n/a");
            }

            char title[256];
            if (g_spout->IsConnected()) {
                _snprintf_s(title, sizeof(title), _TRUNCATE,
                            "%s | %ux%u | %s | %s | draw %.0f fps",
                            g_spout->GetSenderName(),
                            g_spout->GetSenderWidth(), g_spout->GetSenderHeight(),
                            g_useCpu ? "CPU" : "GPU",
                            recvText, drawFps);
            } else {
                _snprintf_s(title, sizeof(title), _TRUNCATE,
                            "waiting for sender... | %s | draw %.0f fps",
                            g_useCpu ? "CPU" : "GPU", drawFps);
            }
            SetWindowTextA(hwnd, title);
            printf("%s\n", title);
            frames = 0;
            t0 = now;
        }
    }

    // Cleanup.
    g_senderCounter.Close();
    g_spout->ReleaseReceiver();
    g_spout->Release();
    delete[] g_pixels;
    if (g_texture) glDeleteTextures(1, &g_texture);
    wglMakeCurrent(nullptr, nullptr);
    wglDeleteContext(hglrc);
    ReleaseDC(hwnd, hdc);
    DestroyWindow(hwnd);
    return 0;
}
