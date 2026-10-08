// Cross-process frame counter shared by SpoutSender and SpoutReceiver.
//
// Why this exists: Spout's own frame counter (GetSenderFrame / GetSenderFps) is
// gated on the registry value HKCU\Software\Leading Edge\Spout\Framecount, and
// falls back to the display refresh rate when that setting is absent. A test
// tool that wants the real number therefore cannot rely on it. Instead the
// sender publishes its own count here, in a named shared-memory block:
//
//   - the sender bumps the counter for every frame SendTexture reports success
//     for, and
//   - the receiver reads the total and derives a true incoming frame rate.
//
// The mapping name is derived from the Spout sender name, so a receiver can
// attach to the counter belonging to whichever sender it connected to. Nothing
// is written to the registry and nothing outside these two processes is
// affected.
//
// All members are 32-bit so the layout is identical for 32- and 64-bit builds.

#pragma once

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#include <cstdio>

namespace spouttest {

// Shared layout written by the sender and read by the receiver.
struct FrameCounter {
    volatile LONG frames; // total frames the sender published
    volatile LONG width;  // sender frame width (diagnostic)
    volatile LONG height; // sender frame height (diagnostic)
};

class FrameCounterMap {
public:
    FrameCounterMap() = default;
    ~FrameCounterMap() { Close(); }

    FrameCounterMap(const FrameCounterMap&) = delete;
    FrameCounterMap& operator=(const FrameCounterMap&) = delete;

    // Sender side: create the counter, or reuse one left behind by a previous
    // run of the same sender name and restart its count at zero.
    bool Create(const char* senderName) {
        Close();
        char name[512];
        MakeName(senderName, name, sizeof(name));

        HANDLE h = CreateFileMappingA(INVALID_HANDLE_VALUE, nullptr,
                                      PAGE_READWRITE, 0, sizeof(FrameCounter), name);
        if (!h) return false;

        const bool existed = (GetLastError() == ERROR_ALREADY_EXISTS);
        FrameCounter* p = MapView(h, FILE_MAP_ALL_ACCESS);
        if (!p) { CloseHandle(h); return false; }

        // Fresh mapping: zero everything. Reused mapping: restart the count so a
        // receiver holding the same view sees the new run from frame 0.
        if (!existed) { p->width = 0; p->height = 0; }
        InterlockedExchange(&p->frames, 0);

        handle_ = h;
        view_ = p;
        return true;
    }

    // Receiver side: attach to an existing counter. Returns false until the
    // sender has created one (or when the sender is not one of our test tools).
    bool Open(const char* senderName) {
        Close();
        char name[512];
        MakeName(senderName, name, sizeof(name));

        HANDLE h = OpenFileMappingA(FILE_MAP_READ, FALSE, name);
        if (!h) return false;

        FrameCounter* p = MapView(h, FILE_MAP_READ);
        if (!p) { CloseHandle(h); return false; }

        handle_ = h;
        view_ = p;
        return true;
    }

    void Close() {
        if (view_) { UnmapViewOfFile(view_); view_ = nullptr; }
        if (handle_) { CloseHandle(handle_); handle_ = nullptr; }
    }

    bool valid() const { return view_ != nullptr; }

    // Sender: count one successfully sent frame.
    void Increment() {
        if (view_) InterlockedIncrement(&view_->frames);
    }

    void SetSize(unsigned int w, unsigned int h) {
        if (view_) {
            InterlockedExchange(&view_->width, static_cast<LONG>(w));
            InterlockedExchange(&view_->height, static_cast<LONG>(h));
        }
    }

    long Frames() const { return view_ ? static_cast<long>(view_->frames) : 0; }

private:
    static FrameCounter* MapView(HANDLE h, DWORD access) {
        return static_cast<FrameCounter*>(
            MapViewOfFile(h, access, 0, 0, sizeof(FrameCounter)));
    }

    // The mapping name is derived from the sender name. Characters that are
    // invalid in a kernel object name (backslash separates the namespace) are
    // replaced so an unusual sender name cannot break the mapping.
    static void MakeName(const char* senderName, char* out, size_t outSize) {
        char safe[256];
        const char* src = (senderName && *senderName) ? senderName : "unnamed";
        size_t n = 0;
        for (; src[n] && n < sizeof(safe) - 1; ++n) {
            const char c = src[n];
            safe[n] = (c == '\\' || c == '/' || c == ':' || c == '*' || c == '?' ||
                       c == '"' || c == '<' || c == '>' || c == '|') ? '_' : c;
        }
        safe[n] = 0;
        _snprintf_s(out, outSize, _TRUNCATE, "SpoutTestFrameCounter_%s", safe);
    }

    HANDLE handle_ = nullptr;
    FrameCounter* view_ = nullptr;
};

} // namespace spouttest
