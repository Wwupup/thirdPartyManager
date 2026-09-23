
#ifndef HEADER_GUARD_OSGFFMPEG_FFMPEG_DECODER_VIDEO_H
#define HEADER_GUARD_OSGFFMPEG_FFMPEG_DECODER_VIDEO_H


#include "FFmpegHeaders.hpp"
#include "BoundedMessageQueue.hpp"
#include "FFmpegClocks.hpp"
#include "FFmpegPacket.hpp"

#include <OpenThreads/Thread>
#include <atomic>
#include <vector>

namespace osgFFmpeg {

class FramePtr
{
    public:
    
        typedef AVFrame T;
    
        explicit FramePtr() : _ptr(0) {}
        explicit FramePtr(T* ptr) : _ptr(ptr) {}
        
        ~FramePtr()
        {
            cleanup();
        }
        
        T* get() { return _ptr; }

        T * operator-> () const // never throws
        {
            return _ptr;
        }

        void reset(T* ptr) 
        {
            if (ptr==_ptr) return;
            cleanup();
            _ptr = ptr;
        }

        void cleanup()
        {
            if (_ptr) av_free(_ptr);
            _ptr = 0;
        }
        
        

    protected:
    
        T* _ptr;
};

class FFmpegDecoderVideo : public OpenThreads::Thread
{
public:

    typedef BoundedMessageQueue<FFmpegPacket> PacketQueue;
    typedef void (* PublishFunc) (const FFmpegDecoderVideo & decoder, void * user_data);

    FFmpegDecoderVideo(PacketQueue & packets, FFmpegClocks & clocks);
    ~FFmpegDecoderVideo();

    void open(AVStream * stream, bool flip_vertical);
    void pause(bool pause);
    void close(bool waitForThreadToExit);

    virtual void run();

    void setUserData(void * user_data);
    void setPublishCallback(PublishFunc function);

    // Exact seek. With a target set, the decoder keeps decoding but neither converts
    // nor publishes until the first frame COVERING the target arrives; that frame is
    // the landing, and the pacing clock is re-anchored at it. Without this, a seek
    // lands on the nearest keyframe and everything downstream is a whole GOP out.
    //
    // Written by the decoder thread, read by the video thread.
    void setSeekTarget(double time_sec);
    void clearSeekTarget();
    bool seekPending() const;

    // PTS of the frame most recently PUBLISHED, i.e. the one on screen. This is the
    // only reading that describes what the viewer sees: the clocks describe the
    // demuxer/audio position and can sit a whole GOP away from the picture.
    double publishedPts() const;

    int width() const;
    int height() const;
    float pixelAspectRatio() const;
    bool alphaChannel() const;
    double frameRate() const;
    const uint8_t * image() const;

private:

    typedef std::vector<uint8_t> Buffer;

    void decodeLoop();
    void findAspectRatio();
    void publishFrame(double delay, bool audio_disabled, double pts);
    // Everything that happens to one decoded frame: its PTS, the exact-seek landing
    // test and the publish. Shared by the packet loop and by the end-of-stream drain,
    // which is the only way the frames the decoder still holds ever get out.
    void processDecodedFrame(const FFmpegPacket & packet);
    // Asks the decoder for the frames it is still holding: frame threading keeps up to
    // thread_count-1 in flight, and a B-frame stream holds its reorder delay as well.
    void drainDecoder();
    double synchronizeVideo(double pts);
    void yuva420pToRgba(AVPicture *dst, AVPicture *src, int width, int height);
    void flipBufferVerticalRgb24(uint8_t* buffer, int width, int height);

    int convert(AVPicture *dst, int dst_pix_fmt, AVPicture *src,
                int src_pix_fmt, int src_width, int src_height);


    static int getBuffer(AVCodecContext * context, AVFrame * picture, int flags);
    static void freeBuffer(void * opaque, uint8_t *data);

    PacketQueue &           m_packets;
    FFmpegClocks &          m_clocks;
    AVStream *              m_stream;
    AVCodecContext *        m_context;
    AVCodec *               m_codec;
    const uint8_t *         m_packet_data;
    int                     m_bytes_remaining;
    int64_t                 m_packet_pts;
    
    FramePtr                m_frame;
    FramePtr                m_frame_rgba;
    Buffer                  m_buffer_rgba[2];
    int                     m_writeBuffer;

    void *                  m_user_data;
    PublishFunc             m_publish_func;

    double                  m_frame_rate;
    float                   m_pixel_aspect_ratio;
    int                     m_width;
    int                     m_height;
    size_t                  m_next_frame_index;
    bool                    m_alpha_channel;
    bool                    m_flip_vertical;

    bool                    m_paused;
    volatile bool           m_exit;

    std::atomic<bool>       m_seek_pending;
    std::atomic<double>     m_seek_target_sec;
    std::atomic<double>     m_published_pts;
    int                     m_seek_skipped_frames;
    int                     m_packets_since_seek;
    double                  m_last_decoded_pts;
    bool                    m_has_decoded_frame;

    // Where the time of an exact seek goes. Without this the only number available is
    // the end-to-end latency, which cannot tell "the decoder is slow" from "the frames
    // are being handed over slowly".
    double                  m_seek_total_decode_ms;
    int                     m_seek_frames_seen;
    osg::Timer_t            m_seek_start_tick;
    
#ifdef USE_SWSCALE    
    struct SwsContext *     m_swscale_ctx;
#endif
};





inline void FFmpegDecoderVideo::setUserData(void * const user_data)
{
    m_user_data = user_data;
}


inline void FFmpegDecoderVideo::setPublishCallback(const PublishFunc function)
{
    m_publish_func = function;
}


inline void FFmpegDecoderVideo::setSeekTarget(const double time_sec)
{
    m_seek_target_sec.store(time_sec, std::memory_order_relaxed);
    m_seek_skipped_frames = 0;
    m_packets_since_seek = 0;
    m_seek_total_decode_ms = 0.0;
    m_seek_frames_seen = 0;
    m_seek_start_tick = osg::Timer::instance()->tick();
    m_seek_pending.store(true, std::memory_order_relaxed);
}


inline void FFmpegDecoderVideo::clearSeekTarget()
{
    m_seek_pending.store(false, std::memory_order_relaxed);
}


inline bool FFmpegDecoderVideo::seekPending() const
{
    return m_seek_pending.load(std::memory_order_relaxed);
}


inline double FFmpegDecoderVideo::publishedPts() const
{
    return m_published_pts.load(std::memory_order_relaxed);
}


inline int FFmpegDecoderVideo::width() const
{
    return m_width;
}


inline int FFmpegDecoderVideo::height() const
{
    return m_height;
}


inline float FFmpegDecoderVideo::pixelAspectRatio() const
{
    return m_pixel_aspect_ratio;
}


inline bool FFmpegDecoderVideo::alphaChannel() const
{
    return m_alpha_channel;
}


inline double FFmpegDecoderVideo::frameRate() const
{
    return m_frame_rate;
}


inline const uint8_t * FFmpegDecoderVideo::image() const
{
    return &((m_buffer_rgba[1-m_writeBuffer])[0]);
}



} // namespace osgFFmpeg



#endif // HEADER_GUARD_OSGFFMPEG_FFMPEG_DECODER_VIDEO_H
