// Minimal Spout sender for verifying a SpoutLibrary receiver.
// Win32 + WGL + FBO + fragment shader, so the pattern is generated entirely on
// the GPU (no per-frame CPU pixel work). No third-party dependencies.
//
// Usage: SpoutSender.exe [senderName] [width] [height] [-fps N]
//   defaults: "Spout Sender" 1920 1080, no frame rate limit
//
// The sender publishes its own frame counter in named shared memory (see
// ../spout_common/FrameCounter.h) so a receiver can measure the true frame rate.
// It counts only frames SendTexture reports success for.

#include <windows.h>
#include <GL/gl.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include <SpoutLibrary/SpoutLibrary.h>

#include "../spout_common/FrameCounter.h"

// Hybrid-GPU drivers read these exported symbols from the process executable
// before the first graphics context is created; this pins the sender to the
// discrete GPU so its Spout shared texture lives on the same adapter as the
// receiver (which exports the same symbols).
extern "C" {
__declspec(dllexport) unsigned long NvOptimusEnablement = 0x00000001;
__declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1;
}

// The Windows GL 1.1 header does not define these.
typedef char GLchar;

#ifndef GL_FRAMEBUFFER
#define GL_FRAMEBUFFER 0x8D40
#define GL_COLOR_ATTACHMENT0 0x8CE0
#define GL_FRAMEBUFFER_COMPLETE 0x8CD5
#define GL_VERTEX_SHADER 0x8B31
#define GL_FRAGMENT_SHADER 0x8B30
#define GL_COMPILE_STATUS 0x8B81
#define GL_LINK_STATUS 0x8B82
#endif

// FBO (GL 3.0) and shader (GL 2.0) entry points, loaded at runtime.
typedef void (APIENTRY *PFNGLGENFRAMEBUFFERSPROC)(GLsizei, GLuint*);
typedef void (APIENTRY *PFNGLBINDFRAMEBUFFERPROC)(GLenum, GLuint);
typedef void (APIENTRY *PFNGLFRAMEBUFFERTEXTURE2DPROC)(GLenum, GLenum, GLenum, GLuint, GLint);
typedef GLenum (APIENTRY *PFNGLCHECKFRAMEBUFFERSTATUSPROC)(GLenum);
typedef GLuint (APIENTRY *PFNGLCREATESHADERPROC)(GLenum);
typedef void (APIENTRY *PFNGLSHADERSOURCEPROC)(GLuint, GLsizei, const GLchar* const*, const GLint*);
typedef void (APIENTRY *PFNGLCOMPILESHADERPROC)(GLuint);
typedef void (APIENTRY *PFNGLGETSHADERIVPROC)(GLuint, GLenum, GLint*);
typedef void (APIENTRY *PFNGLGETSHADERINFOLOGPROC)(GLuint, GLsizei, GLsizei*, GLchar*);
typedef GLuint (APIENTRY *PFNGLCREATEPROGRAMPROC)(void);
typedef void (APIENTRY *PFNGLATTACHSHADERPROC)(GLuint, GLuint);
typedef void (APIENTRY *PFNGLLINKPROGRAMPROC)(GLuint);
typedef void (APIENTRY *PFNGLGETPROGRAMIVPROC)(GLuint, GLenum, GLint*);
typedef void (APIENTRY *PFNGLGETPROGRAMINFOLOGPROC)(GLuint, GLsizei, GLsizei*, GLchar*);
typedef void (APIENTRY *PFNGLUSEPROGRAMPROC)(GLuint);
typedef GLint (APIENTRY *PFNGLGETUNIFORMLOCATIONPROC)(GLuint, const GLchar*);
typedef void (APIENTRY *PFNGLUNIFORM1FPROC)(GLint, GLfloat);
typedef void (APIENTRY *PFNGLUNIFORM2FPROC)(GLint, GLfloat, GLfloat);
typedef void (APIENTRY *PFNGLDELETESHADERPROC)(GLuint);
typedef void (APIENTRY *PFNGLDELETEPROGRAMPROC)(GLuint);

struct GLProcs {
    PFNGLGENFRAMEBUFFERSPROC GenFramebuffers;
    PFNGLBINDFRAMEBUFFERPROC BindFramebuffer;
    PFNGLFRAMEBUFFERTEXTURE2DPROC FramebufferTexture2D;
    PFNGLCHECKFRAMEBUFFERSTATUSPROC CheckFramebufferStatus;
    PFNGLCREATESHADERPROC CreateShader;
    PFNGLSHADERSOURCEPROC ShaderSource;
    PFNGLCOMPILESHADERPROC CompileShader;
    PFNGLGETSHADERIVPROC GetShaderiv;
    PFNGLGETSHADERINFOLOGPROC GetShaderInfoLog;
    PFNGLCREATEPROGRAMPROC CreateProgram;
    PFNGLATTACHSHADERPROC AttachShader;
    PFNGLLINKPROGRAMPROC LinkProgram;
    PFNGLGETPROGRAMIVPROC GetProgramiv;
    PFNGLGETPROGRAMINFOLOGPROC GetProgramInfoLog;
    PFNGLUSEPROGRAMPROC UseProgram;
    PFNGLGETUNIFORMLOCATIONPROC GetUniformLocation;
    PFNGLUNIFORM1FPROC Uniform1f;
    PFNGLUNIFORM2FPROC Uniform2f;
    PFNGLDELETESHADERPROC DeleteShader;
    PFNGLDELETEPROGRAMPROC DeleteProgram;
};
static GLProcs glf = {};

static SPOUTLIBRARY* g_spout = nullptr;
static GLuint g_texture = 0;
static GLuint g_fbo = 0;
static GLuint g_program = 0;
static GLint g_uTime = -1;
static GLint g_uRes = -1;
static bool g_running = true;
static int g_width = 1920;
static int g_height = 1080;
static spouttest::FrameCounterMap g_frameCounter;
static double g_targetFps = 0.0;   // 0 = run as fast as the loop allows
static double g_frameStart = 0.0;

// Monotonic seconds, for the optional frame rate limit.
static double NowSeconds() {
    static LARGE_INTEGER freq = {};
    if (freq.QuadPart == 0) QueryPerformanceFrequency(&freq);
    LARGE_INTEGER counter;
    QueryPerformanceCounter(&counter);
    return static_cast<double>(counter.QuadPart) / static_cast<double>(freq.QuadPart);
}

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

static bool load_gl_extensions() {
    glf.GenFramebuffers = (PFNGLGENFRAMEBUFFERSPROC)wglGetProcAddress("glGenFramebuffers");
    glf.BindFramebuffer = (PFNGLBINDFRAMEBUFFERPROC)wglGetProcAddress("glBindFramebuffer");
    glf.FramebufferTexture2D = (PFNGLFRAMEBUFFERTEXTURE2DPROC)wglGetProcAddress("glFramebufferTexture2D");
    glf.CheckFramebufferStatus = (PFNGLCHECKFRAMEBUFFERSTATUSPROC)wglGetProcAddress("glCheckFramebufferStatus");
    glf.CreateShader = (PFNGLCREATESHADERPROC)wglGetProcAddress("glCreateShader");
    glf.ShaderSource = (PFNGLSHADERSOURCEPROC)wglGetProcAddress("glShaderSource");
    glf.CompileShader = (PFNGLCOMPILESHADERPROC)wglGetProcAddress("glCompileShader");
    glf.GetShaderiv = (PFNGLGETSHADERIVPROC)wglGetProcAddress("glGetShaderiv");
    glf.GetShaderInfoLog = (PFNGLGETSHADERINFOLOGPROC)wglGetProcAddress("glGetShaderInfoLog");
    glf.CreateProgram = (PFNGLCREATEPROGRAMPROC)wglGetProcAddress("glCreateProgram");
    glf.AttachShader = (PFNGLATTACHSHADERPROC)wglGetProcAddress("glAttachShader");
    glf.LinkProgram = (PFNGLLINKPROGRAMPROC)wglGetProcAddress("glLinkProgram");
    glf.GetProgramiv = (PFNGLGETPROGRAMIVPROC)wglGetProcAddress("glGetProgramiv");
    glf.GetProgramInfoLog = (PFNGLGETPROGRAMINFOLOGPROC)wglGetProcAddress("glGetProgramInfoLog");
    glf.UseProgram = (PFNGLUSEPROGRAMPROC)wglGetProcAddress("glUseProgram");
    glf.GetUniformLocation = (PFNGLGETUNIFORMLOCATIONPROC)wglGetProcAddress("glGetUniformLocation");
    glf.Uniform1f = (PFNGLUNIFORM1FPROC)wglGetProcAddress("glUniform1f");
    glf.Uniform2f = (PFNGLUNIFORM2FPROC)wglGetProcAddress("glUniform2f");
    glf.DeleteShader = (PFNGLDELETESHADERPROC)wglGetProcAddress("glDeleteShader");
    glf.DeleteProgram = (PFNGLDELETEPROGRAMPROC)wglGetProcAddress("glDeleteProgram");

    if (!glf.GenFramebuffers || !glf.BindFramebuffer || !glf.FramebufferTexture2D ||
        !glf.CheckFramebufferStatus || !glf.CreateShader || !glf.CompileShader ||
        !glf.CreateProgram || !glf.LinkProgram || !glf.UseProgram) {
        printf("Failed to load required OpenGL functions.\n");
        return false;
    }
    return true;
}

static GLuint compile_shader(GLenum type, const char* src) {
    GLuint s = glf.CreateShader(type);
    glf.ShaderSource(s, 1, &src, nullptr);
    glf.CompileShader(s);
    GLint ok = 0;
    glf.GetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char log[1024];
        glf.GetShaderInfoLog(s, sizeof(log), nullptr, log);
        printf("Shader compile error: %s\n", log);
    }
    return s;
}

static GLuint link_program(const char* vs, const char* fs) {
    GLuint vsid = compile_shader(GL_VERTEX_SHADER, vs);
    GLuint fsid = compile_shader(GL_FRAGMENT_SHADER, fs);
    GLuint prog = glf.CreateProgram();
    glf.AttachShader(prog, vsid);
    glf.AttachShader(prog, fsid);
    glf.LinkProgram(prog);
    GLint ok = 0;
    glf.GetProgramiv(prog, GL_LINK_STATUS, &ok);
    if (!ok) {
        char log[1024];
        glf.GetProgramInfoLog(prog, sizeof(log), nullptr, log);
        printf("Program link error: %s\n", log);
    }
    glf.DeleteShader(vsid);
    glf.DeleteShader(fsid);
    return prog;
}

static void print_usage() {
    printf(
        "SpoutSender - minimal Spout sender (GPU shader, no CPU pixel work)\n"
        "\n"
        "Usage:\n"
        "  SpoutSender.exe [senderName] [width] [height] [-fps N]\n"
        "\n"
        "Options:\n"
        "  -h, --help   Show this help and exit.\n"
        "  -fps N       Limit the send rate to N frames per second. Without it\n"
        "               the sender runs as fast as its loop allows (usually the\n"
        "               display refresh rate). Handy for checking that a\n"
        "               receiver's reported frame rate is real.\n"
        "\n"
        "Arguments:\n"
        "  senderName   Sender name to publish (default \"Spout Sender\").\n"
        "  width        Frame width in pixels (default 1920).\n"
        "  height       Frame height in pixels (default 1080).\n"
        "\n"
        "Examples:\n"
        "  SpoutSender.exe\n"
        "  SpoutSender.exe MySender 7680 4320\n"
        "  SpoutSender.exe MySender 1920 1080 -fps 30\n"
        "\n"
        "Run with ESC or close the window to stop sending.\n");
}

int main(int argc, char** argv) {
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "-h") == 0 ||
            std::strcmp(argv[i], "--help") == 0 ||
            std::strcmp(argv[i], "/?") == 0) {
            print_usage();
            return 0;
        }
    }

    // Optional "-fps N": limit the send rate so a receiver's measured frame
    // rate can be checked against a known value. The flag and its value are
    // removed from the positional arguments below.
    int fpsFlag = -1;
    for (int i = 1; i + 1 < argc; ++i) {
        if (std::strcmp(argv[i], "-fps") == 0) {
            g_targetFps = atof(argv[i + 1]);
            if (g_targetFps < 0.0) g_targetFps = 0.0;
            fpsFlag = i;
            break;
        }
    }

    const char* positional[8] = {};
    int npos = 0;
    for (int i = 1; i < argc && npos < 8; ++i) {
        if (fpsFlag >= 0 && (i == fpsFlag || i == fpsFlag + 1)) continue;
        positional[npos++] = argv[i];
    }

    const char* senderName = "Spout Sender";
    if (npos > 0) senderName = positional[0];
    if (npos > 1) g_width = atoi(positional[1]);
    if (npos > 2) g_height = atoi(positional[2]);
    if (g_width < 1) g_width = 1920;
    if (g_height < 1) g_height = 1080;

    // 1. Window that hosts the GL context (small; the real texture is 1920x1080).
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc = {};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hinst;
    wc.lpszClassName = "SpoutSender";
    wc.hCursor = LoadCursorA(nullptr, IDC_ARROW);
    RegisterClassA(&wc);

    const int winW = 640, winH = 360;
    RECT rc = {0, 0, winW, winH};
    AdjustWindowRect(&rc, WS_OVERLAPPEDWINDOW, FALSE);
    HWND hwnd = CreateWindowA("SpoutSender", senderName,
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

    // Check the GPU's max texture size and clamp the requested frame to it.
    GLint maxTexSize = 0;
    glGetIntegerv(GL_MAX_TEXTURE_SIZE, &maxTexSize);
    printf("GL_MAX_TEXTURE_SIZE = %d\n", maxTexSize);
    if (g_width > maxTexSize || g_height > maxTexSize) {
        printf("WARNING: requested %dx%d exceeds the GPU limit (%d); "
               "clamping to fit.\n", g_width, g_height, maxTexSize);
        if (g_width > maxTexSize) g_width = maxTexSize;
        if (g_height > maxTexSize) g_height = maxTexSize;
    }

    // 3. Load FBO + shader entry points.
    if (!load_gl_extensions()) return 1;

    // 4. Spout sender.
    g_spout = GetSpout();
    if (!g_spout) { printf("GetSpout() returned null\n"); return 1; }
    if (!g_spout->CreateSender(senderName, g_width, g_height, 0)) {
        printf("CreateSender failed\n");
        return 1;
    }
    printf("Sending \"%s\" %dx%d (ESC or close window to stop)\n",
           senderName, g_width, g_height);
    if (g_targetFps > 0.0)
        printf("Frame rate limited to %.0f fps\n", g_targetFps);

    // Publish a frame counter the receiver can read back for a real frame rate.
    if (g_frameCounter.Create(senderName)) {
        g_frameCounter.SetSize((unsigned int)g_width, (unsigned int)g_height);
    } else {
        printf("WARNING: could not create the shared frame counter; "
               "the receiver will show its frame rate as n/a.\n");
    }

    // 5. Texture + FBO + shader program.
    glGenTextures(1, &g_texture);
    glBindTexture(GL_TEXTURE_2D, g_texture);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, g_width, g_height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    glBindTexture(GL_TEXTURE_2D, 0);

    glf.GenFramebuffers(1, &g_fbo);
    glf.BindFramebuffer(GL_FRAMEBUFFER, g_fbo);
    glf.FramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, g_texture, 0);
    if (glf.CheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) {
        printf("Framebuffer is not complete.\n");
        return 1;
    }
    glf.BindFramebuffer(GL_FRAMEBUFFER, 0);

    static const char* kVertexShader = R"GLSL(
#version 120
void main() {
    gl_Position = gl_Vertex;
}
)GLSL";

    static const char* kFragmentShader = R"GLSL(
#version 120
uniform float u_time;
uniform vec2  u_res;
void main() {
    float x = gl_FragCoord.x;
    float y = gl_FragCoord.y;
    float band = mod(floor(x / 32.0) + floor(y / 32.0), 2.0);
    vec3 bg;
    bg.r = band > 0.5 ? 1.0 : 0.0;
    bg.g = x / u_res.x;
    bg.b = y / u_res.y;
    float stripe = mod(u_time * 180.0, u_res.x);
    float inStripe = step(stripe, x) * step(x, stripe + 16.0);
    vec3 col = mix(bg, vec3(1.0), inStripe);
    gl_FragColor = vec4(col, 1.0);
}
)GLSL";

    g_program = link_program(kVertexShader, kFragmentShader);
    g_uTime = glf.GetUniformLocation(g_program, "u_time");
    g_uRes = glf.GetUniformLocation(g_program, "u_res");

    unsigned int frames = 0;
    DWORD t0 = GetTickCount();
    g_frameStart = NowSeconds();

    // 6. Main loop.
    while (g_running) {
        MSG msg;
        while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) g_running = false;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }

        double t = GetTickCount() / 1000.0;

        // Render the pattern into the texture on the GPU.
        glf.BindFramebuffer(GL_FRAMEBUFFER, g_fbo);
        glViewport(0, 0, g_width, g_height);
        glf.UseProgram(g_program);
        glf.Uniform1f(g_uTime, (float)t);
        glf.Uniform2f(g_uRes, (float)g_width, (float)g_height);
        glBegin(GL_QUADS);
        glVertex2f(-1.0f, -1.0f);
        glVertex2f(1.0f, -1.0f);
        glVertex2f(1.0f, 1.0f);
        glVertex2f(-1.0f, 1.0f);
        glEnd();
        glf.UseProgram(0);
        glf.BindFramebuffer(GL_FRAMEBUFFER, 0);

        // Count only frames the sender actually published. If SendTexture
        // fails (no receiver-time access, interop error, ...) the frame is not
        // counted, so the reported rate is the true send rate.
        if (g_spout->SendTexture(g_texture, GL_TEXTURE_2D, g_width, g_height, true)) {
            g_frameCounter.Increment();
            ++frames;
        }

        // Show the sent texture in the small window as a sanity check.
        glViewport(0, 0, winW, winH);
        glClearColor(0.05f, 0.05f, 0.05f, 1.0f);
        glClear(GL_COLOR_BUFFER_BIT);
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
        SwapBuffers(hdc);

        // Optional frame rate limit: pace the whole loop to the target rate.
        if (g_targetFps > 0.0) {
            const double target = 1.0 / g_targetFps;
            const double elapsed = NowSeconds() - g_frameStart;
            if (elapsed < target) {
                const double remain = target - elapsed;
                if (remain > 0.002)
                    Sleep(static_cast<DWORD>((remain - 0.001) * 1000.0));
                while (NowSeconds() - g_frameStart < target) { /* spin the last millisecond */ }
            }
            g_frameStart = NowSeconds();
        }

        DWORD now = GetTickCount();
        if (now - t0 >= 1000) {
            double fps = frames * 1000.0 / (double)(now - t0);
            char title[256];
            _snprintf_s(title, sizeof(title), _TRUNCATE,
                        "%s | %dx%d | sent %.0f fps",
                        senderName, g_width, g_height, fps);
            SetWindowTextA(hwnd, title);
            printf("%s\n", title);
            frames = 0;
            t0 = now;
        }
    }

    // Cleanup.
    g_spout->ReleaseSender();
    g_spout->Release();
    g_frameCounter.Close();
    if (g_program) glf.DeleteProgram(g_program);
    glDeleteTextures(1, &g_texture);
    wglMakeCurrent(nullptr, nullptr);
    wglDeleteContext(hglrc);
    ReleaseDC(hwnd, hdc);
    DestroyWindow(hwnd);
    return 0;
}
