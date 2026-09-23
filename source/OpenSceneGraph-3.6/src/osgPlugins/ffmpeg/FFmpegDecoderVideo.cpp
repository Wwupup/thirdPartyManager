#include "FFmpegDecoderVideo.hpp"

#include <osg/Notify>
#include <osg/Timer>

#include <stdexcept>
#include <string.h>

namespace osgFFmpeg {

// TODO - add support for using RGB or RGBA pixel format.
// Note from Jason Daly in a osg-submissions thread, "The pix_fmt field of AVCodecContext will indicate the pixel format of the decoded video"


FFmpegDecoderVideo::FFmpegDecoderVideo(PacketQueue & packets, FFmpegClocks & clocks) :
    m_packets(packets),
    m_clocks(clocks),
    m_stream(0),
    m_context(0),
    m_codec(0),
    m_packet_data(0),
    m_bytes_remaining(0),
    m_packet_pts(AV_NOPTS_VALUE),
    m_writeBuffer(0),
    m_user_data(0),
    m_publish_func(0),
    m_flip_vertical(false),
    m_paused(true),
    m_exit(false),
    m_seek_pending(false),
    m_seek_target_sec(0.0),
    m_published_pts(0.0),
    m_seek_skipped_frames(0),
    m_packets_since_seek(0),
    m_last_decoded_pts(0.0),
    m_has_decoded_frame(false),
    m_seek_total_decode_ms(0.0),
    m_seek_frames_seen(0),
    m_seek_start_tick(0)
#ifdef USE_SWSCALE
    ,m_swscale_ctx(0)
#endif
{

}



FFmpegDecoderVideo::~FFmpegDecoderVideo()
{
    OSG_INFO<<"Destructing FFmpegDecoderVideo..."<<std::endl;

    this->close(true);

#ifdef USE_SWSCALE
    if (m_swscale_ctx)
    {
        sws_freeContext(m_swscale_ctx);
        m_swscale_ctx = 0;
    }
#endif

    if (m_context)
    {
        avcodec_close(m_context);
    }

    OSG_INFO<<"Destructed FFmpegDecoderVideo"<<std::endl;
}



void FFmpegDecoderVideo::open(AVStream * const stream, bool flip_vertical)
{
    m_stream = stream;
    m_context = stream->codec;
    m_flip_vertical = flip_vertical;

    // Trust the video size given at this point
    // (avcodec_open seems to sometimes return a 0x0 size)
    m_width = m_context->width;
    m_height = m_context->height;
    findAspectRatio();

    // Find out whether we support Alpha channel
    m_alpha_channel = (m_context->pix_fmt == AV_PIX_FMT_YUVA420P);

    // Find out the framerate
    #if LIBAVCODEC_VERSION_MAJOR >= 56
    m_frame_rate = av_q2d(stream->avg_frame_rate);
    #else
    m_frame_rate = av_q2d(stream->r_frame_rate);
    #endif

    // Find the decoder for the video stream
    m_codec = avcodec_find_decoder(m_context->codec_id);

    if (m_codec == 0)
        throw std::runtime_error("avcodec_find_decoder() failed");

    // Inform the codec that we can handle truncated bitstreams
    //if (p_codec->capabilities & CODEC_CAP_TRUNCATED)
    //    m_context->flags |= CODEC_FLAG_TRUNCATED;

    // Decode with several threads. Measured on the project's own assets this is
    // 2.9x-5.8x faster than the single-threaded default, and the speed of "decode
    // from the previous keyframe up to the seek target" is exactly the latency of an
    // exact seek, so it decides whether that latency is acceptable at all.
    // Must be set before avcodec_open2(). 0 means "choose from the CPU".
    m_context->thread_count = 0;

    // Open codec
    if (avcodec_open2(m_context, m_codec, NULL) < 0)
        throw std::runtime_error("avcodec_open() failed");

    OSG_INFO << "ffmpeg::video decoder opened with thread_count=" << m_context->thread_count
             << " thread_type=" << m_context->thread_type << std::endl;

    // Allocate video frame
    m_frame.reset(av_frame_alloc());

    // Allocate converted RGB frame
    m_frame_rgba.reset(av_frame_alloc());
    m_buffer_rgba[0].resize(avpicture_get_size(AV_PIX_FMT_RGB24, width(), height()));
    m_buffer_rgba[1].resize(m_buffer_rgba[0].size());

    // Assign appropriate parts of the buffer to image planes in m_frame_rgba
    avpicture_fill((AVPicture *) (m_frame_rgba).get(), &(m_buffer_rgba[0])[0], AV_PIX_FMT_RGB24, width(), height());

    // Override get_buffer()/release_buffer() from codec context in order to retrieve the PTS of each frame.
    m_context->opaque = this;
    m_context->get_buffer2 = getBuffer;
}


void FFmpegDecoderVideo::close(bool waitForThreadToExit)
{
    if (isRunning())
    {
        m_exit = true;
        if (waitForThreadToExit)
            join();
    }
}

void FFmpegDecoderVideo::pause(bool pause)
{
    if(pause)
        m_paused = true;
    else
        m_paused = false;
}

void FFmpegDecoderVideo::run()
{
    try
    {
        decodeLoop();
    }

    catch (const std::exception & error)
    {
        OSG_WARN << "FFmpegDecoderVideo::run : " << error.what() << std::endl;
    }

    catch (...)
    {
        OSG_WARN << "FFmpegDecoderVideo::run : unhandled exception" << std::endl;
    }
}



void FFmpegDecoderVideo::decodeLoop()
{
    FFmpegPacket packet;
    double pts;

    while (! m_exit)
    {
        // Work on the current packet until we have decoded all of it

        while (m_bytes_remaining > 0)
        {
            // Save global PTS to be stored in m_frame via getBuffer()

            m_packet_pts = packet.packet.pts;

            // Decode video frame

            int frame_finished = 0;

            // We want to use the entire packet since some codecs will require extra information for decoding
            const osg::Timer_t decode_start = osg::Timer::instance()->tick();
            const int bytes_decoded = avcodec_decode_video2(m_context, m_frame.get(), &frame_finished, &(packet.packet));
            if (m_seek_pending.load(std::memory_order_relaxed))
                m_seek_total_decode_ms += osg::Timer::instance()->delta_m(decode_start, osg::Timer::instance()->tick());

            if (bytes_decoded < 0)
                throw std::runtime_error("avcodec_decode_video failed()");

            m_bytes_remaining -= bytes_decoded;
            m_packet_data += bytes_decoded;

            // Publish the frame if we have decoded a complete frame
            if (frame_finished)
            {
                ++m_seek_frames_seen;
                processDecodedFrame(packet);
            }
        }

        while(m_paused && !m_exit)
        {
            microSleep(10000);
        }

        // Get the next packet

        pts = 0;

        if (packet.valid())
            packet.clear();

        bool is_empty = true;
        packet = m_packets.timedPop(is_empty, 10);

        if (! is_empty)
        {
            if (packet.type == FFmpegPacket::PACKET_DATA)
            {
                ++m_packets_since_seek;
                m_bytes_remaining = packet.packet.size;
                m_packet_data = packet.packet.data;
            }
            else if (packet.type == FFmpegPacket::PACKET_FLUSH)
            {
                avcodec_flush_buffers(m_context);
            }
            else if (packet.type == FFmpegPacket::PACKET_END_OF_STREAM)
            {
                // Ask for the frames the decoder is still holding BEFORE concluding
                // anything. Frame threading keeps up to thread_count-1 frames in flight
                // and a B-frame stream holds its reorder delay on top, and nothing else
                // ever asks for them: without this drain the last frames of every stream
                // were simply never shown. Measured on a clip with NO B frames at all as
                // 15 frames of 600 lost - exactly the 16-thread pipeline depth.
                drainDecoder();

                if (m_seek_pending.load(std::memory_order_relaxed))
                {
                    // Still pending after the drain, so the target is past the end of
                    // what this stream has. Land on the last frame we decoded (best
                    // effort) rather than leaving the seek hanging - a pending seek that
                    // can never be satisfied is the failure mode this change removes.
                    m_seek_pending.store(false, std::memory_order_relaxed);
                    m_seek_skipped_frames = 0;
                    OSG_WARN << "ffmpeg::seek target " << m_seek_target_sec.load(std::memory_order_relaxed)
                             << "s is past the end of the stream (last frame "
                             << m_last_decoded_pts << "s); landing there" << std::endl;
                    if (m_has_decoded_frame)
                    {
                        m_clocks.seek(m_last_decoded_pts);
                        m_clocks.setSeekTime(m_last_decoded_pts);
                        publishFrame(0.0, m_clocks.audioDisabled(), m_last_decoded_pts);
                    }
                }
            }
        }
    }
}



// Everything that happens to one decoded frame, in one place, because the
// end-of-stream drain needs exactly the same treatment as the packet loop.
void FFmpegDecoderVideo::processDecodedFrame(const FFmpegPacket & packet)
{
    double pts = 0.0;

#if LIBAVCODEC_VERSION_INT <= AV_VERSION_INT(57,24,102)
    //ffmpeg-3.0 and below
    AVRational timebase;
    // Find out the frame pts
    if (m_frame->pts != int64_t(AV_NOPTS_VALUE))
    {
        pts = m_frame->pts;
        timebase = m_context->time_base;
    }
    else if (packet.packet.dts == int64_t(AV_NOPTS_VALUE) &&
            m_frame->opaque != 0 &&
            *reinterpret_cast<const int64_t*>(m_frame->opaque) != int64_t(AV_NOPTS_VALUE))
    {
        pts = *reinterpret_cast<const int64_t*>(m_frame->opaque);
        timebase = m_stream->time_base;
    }
    else if (packet.packet.dts != int64_t(AV_NOPTS_VALUE))
    {
        pts = packet.packet.dts;
        timebase = m_stream->time_base;
    }
    else
    {
        pts = 0;
        timebase = m_context->time_base;
    }

    pts *= av_q2d(timebase);

#else
    //above ffmpeg-3.0
    if (m_frame->pts != int64_t(AV_NOPTS_VALUE))
    {
        pts = av_q2d(m_stream->time_base) * m_frame->pts;
    }
    else if (packet.packet.dts == int64_t(AV_NOPTS_VALUE) &&
            m_frame->opaque != 0 &&
            *reinterpret_cast<const int64_t*>(m_frame->opaque) != int64_t(AV_NOPTS_VALUE))
    {
        pts = av_q2d(m_stream->time_base) * *reinterpret_cast<const int64_t*>(m_frame->opaque);
    }
    else if (packet.packet.dts != int64_t(AV_NOPTS_VALUE))
    {
        pts = av_q2d(m_stream->time_base) * packet.packet.dts;
    }
    else
    {
        pts = 0;
    }
#endif

    // Whether this frame carries a usable timestamp at all. When it does not (pts is 0
    // above as a placeholder), exact seeking cannot work and must not be attempted.
    const bool pts_known =
        (m_frame->pts != int64_t(AV_NOPTS_VALUE))
        || (packet.packet.dts == int64_t(AV_NOPTS_VALUE)
            && m_frame->opaque != 0
            && *reinterpret_cast<const int64_t*>(m_frame->opaque) != int64_t(AV_NOPTS_VALUE))
        || (packet.packet.dts != int64_t(AV_NOPTS_VALUE));

    // Exact seek: while a target is pending, DECODE ONLY. Converting and publishing
    // every frame between the keyframe and the target would both flash those frames on
    // screen and spend the very time the latency budget is measured in. The frame that
    // COVERS the target is the landing, and only it is published.
    if (m_seek_pending.load(std::memory_order_relaxed))
    {
        const double target_sec = m_seek_target_sec.load(std::memory_order_relaxed);
        const double frame_duration_sec =
            (m_frame_rate > 1e-3) ? (1.0 / m_frame_rate) : (1.0 / 30.0);

        if (!pts_known)
        {
            // No timeline to seek in. Land immediately rather than skipping every
            // remaining frame and freezing the picture.
            m_seek_pending.store(false, std::memory_order_relaxed);
            OSG_WARN << "ffmpeg::seek cannot be exact: stream has no usable timestamps"
                     << std::endl;
        }
        else if (++m_seek_skipped_frames > static_cast<int>(120.0 * (m_frame_rate > 1e-3 ? m_frame_rate : 30.0)))
        {
            // Hard bound on the "pending forever" failure mode: a target the decoder can
            // never reach (a wrong duration, a truncated file) must degrade to showing
            // what we have, not to a frozen picture.
            m_seek_pending.store(false, std::memory_order_relaxed);
            m_seek_skipped_frames = 0;
            OSG_WARN << "ffmpeg::seek gave up looking for target " << target_sec
                     << "s; publishing frame at " << pts << "s instead" << std::endl;
        }
        else if (pts + 0.5 * frame_duration_sec < target_sec)
        {
            m_last_decoded_pts = pts;
            m_has_decoded_frame = true;
            return;
        }
        else
        {
            m_seek_pending.store(false, std::memory_order_relaxed);
            m_seek_skipped_frames = 0;
            // Re-anchor the pacing clock at the frame that actually landed, not at the
            // time that was asked for. Leaving it at the request is what makes the
            // picture race to catch up with its own clock afterwards, and on a file with
            // no audio track that clock is the only thing pacing it.
            m_clocks.seek(pts);
            m_clocks.setSeekTime(pts);
            OSG_INFO << "ffmpeg::seek landed at " << pts << "s (target " << target_sec
                       << "s) frames=" << m_seek_frames_seen
                       << " packets=" << m_packets_since_seek
                       << " decodeMs=" << m_seek_total_decode_ms
                       << " wallMs=" << osg::Timer::instance()->delta_m(m_seek_start_tick, osg::Timer::instance()->tick())
                       << std::endl;
        }
    }

    const double synched_pts = m_clocks.videoSynchClock(m_frame.get(), av_q2d(av_inv_q(m_context->framerate)), pts);
    const double frame_delay = m_clocks.videoRefreshSchedule(synched_pts);

    publishFrame(frame_delay, m_clocks.audioDisabled(), pts);
}



// The frames a decoder still holds are not lost, they are undelivered: ffmpeg hands the
// rest over only when it is asked with an empty packet, and nothing here ever asked.
void FFmpegDecoderVideo::drainDecoder()
{
    if (m_context == 0)
        return;

    AVPacket empty_packet;
    av_init_packet(&empty_packet);
    empty_packet.data = 0;
    empty_packet.size = 0;

    // FFmpegPacket's default constructor leaves pts/dts uninitialised, so both are set
    // explicitly: processDecodedFrame() must fall through to the frame's own PTS.
    FFmpegPacket empty;
    empty.packet.pts = int64_t(AV_NOPTS_VALUE);
    empty.packet.dts = int64_t(AV_NOPTS_VALUE);

    for (int guard = 0; guard < 256; ++guard)
    {
        int frame_finished = 0;
        const int result = avcodec_decode_video2(m_context, m_frame.get(), &frame_finished, &empty_packet);
        if (result < 0 || !frame_finished)
            break;
        ++m_seek_frames_seen;
        processDecodedFrame(empty);
    }
}



void FFmpegDecoderVideo::findAspectRatio()
{
    float ratio = 0.0f;

    if (m_context->sample_aspect_ratio.num != 0)
        ratio = float(av_q2d(m_context->sample_aspect_ratio));

    if (ratio <= 0.0f)
        ratio = 1.0f;

    m_pixel_aspect_ratio = ratio;
}

int FFmpegDecoderVideo::convert(AVPicture *dst, int dst_pix_fmt, AVPicture *src,
            int src_pix_fmt, int src_width, int src_height)
{
    osg::Timer_t startTick = osg::Timer::instance()->tick();
#ifdef USE_SWSCALE
    if (m_swscale_ctx==0)
    {
        m_swscale_ctx = sws_getContext(src_width, src_height, (AVPixelFormat) src_pix_fmt,
                                      src_width, src_height, (AVPixelFormat) dst_pix_fmt,
                                      /*SWS_BILINEAR*/ SWS_BICUBIC, NULL, NULL, NULL);
    }


    OSG_DEBUG<<"Using sws_scale ";

    int result =  sws_scale(m_swscale_ctx,
                            (src->data), (src->linesize), 0, src_height,
                            (dst->data), (dst->linesize));
#else

    OSG_DEBUG<<"Using img_convert ";

    int result = img_convert(dst, dst_pix_fmt, src,
                             src_pix_fmt, src_width, src_height);

#endif
    osg::Timer_t endTick = osg::Timer::instance()->tick();
    OSG_DEBUG<<" time = "<<osg::Timer::instance()->delta_m(startTick,endTick)<<"ms"<<std::endl;

    return result;
}


void FFmpegDecoderVideo::publishFrame(const double delay, bool audio_disabled, const double pts)
{
    // If no publishing function, just ignore the frame
    if (m_publish_func == 0)
        return;

#if 1
    // new code from Jean-Sebasiten Guay - needs testing as we're unclear on the best solution
    // If the display delay is too small, we better skip the frame.
    if (!audio_disabled && delay < -0.010)
        return;
#else
    // original solution that hung on video stream over web.
    // If the display delay is too small, we better skip the frame.
    if (delay < -0.010)
        return;
#endif

    AVPicture * const src = (AVPicture *) m_frame.get();
    AVPicture * const dst = (AVPicture *) m_frame_rgba.get();

    // Assign appropriate parts of the buffer to image planes in m_frame_rgba
    avpicture_fill((AVPicture *) (m_frame_rgba).get(), &(m_buffer_rgba[m_writeBuffer])[0], AV_PIX_FMT_RGB24, width(), height());

    // Convert YUVA420p (i.e. YUV420p plus alpha channel) using our own routine

    if (m_context->pix_fmt == AV_PIX_FMT_YUVA420P)
        yuva420pToRgba(dst, src, width(), height());
    else
        convert(dst, AV_PIX_FMT_RGB24, src, m_context->pix_fmt, width(), height());

    if (m_flip_vertical)
    {
        flipBufferVerticalRgb24(&(m_buffer_rgba[m_writeBuffer])[0], width(), height());
    }

    // Wait 'delay' seconds before publishing the picture.
    int i_delay = static_cast<int>(delay * 1000000 + 0.5);

    while (i_delay > 1000)
    {
        // Avoid infinite/very long loops
        if (m_exit)
            return;

        const int micro_delay = (std::min)(1000000, i_delay);

        OpenThreads::Thread::microSleep(micro_delay);

        i_delay -= micro_delay;
    }

    m_writeBuffer = 1-m_writeBuffer;

    // Recorded only here, at the point the frame is actually handed over: this is the
    // timestamp of the picture on screen, and the only reading a caller may compare
    // against a target. A frame skipped above (delay < -0.010) must not update it.
    m_published_pts.store(pts, std::memory_order_relaxed);

    m_publish_func(* this, m_user_data);
}



void FFmpegDecoderVideo::yuva420pToRgba(AVPicture * const dst, AVPicture * const src, int width, int height)
{
    convert(dst, AV_PIX_FMT_RGB24, src, m_context->pix_fmt, width, height);

    const size_t bpp = 4;

    uint8_t * a_dst = dst->data[0] + 3;

    for (int h = 0; h < height; ++h) {

        const uint8_t * a_src = src->data[3] + h * src->linesize[3];

        for (int w = 0; w < width; ++w) {
            *a_dst = *a_src;
            a_dst += bpp;
            a_src += 1;
        }
    }
}

void FFmpegDecoderVideo::flipBufferVerticalRgb24(uint8_t* buffer, int width, int height)
{
    if (!buffer || width <= 0 || height <= 1) return;

    const int row_bytes = width * 3;
    std::vector<uint8_t> temp(row_bytes);

    for (int y = 0; y < height / 2; ++y)
    {
        uint8_t* top = buffer + y * row_bytes;
        uint8_t* bottom = buffer + (height - 1 - y) * row_bytes;
        memcpy(&temp[0], top, row_bytes);
        memcpy(top, bottom, row_bytes);
        memcpy(bottom, &temp[0], row_bytes);
    }
}

int FFmpegDecoderVideo::getBuffer(AVCodecContext * const context, AVFrame * const picture, int flags)
{
    AVBufferRef *ref;
    const FFmpegDecoderVideo * const this_ = reinterpret_cast<const FFmpegDecoderVideo*>(context->opaque);

    const int result = avcodec_default_get_buffer2(context, picture, flags);
    int64_t * p_pts = reinterpret_cast<int64_t*>( av_malloc(sizeof(int64_t)) );

    *p_pts = this_->m_packet_pts;
    picture->opaque = p_pts;

    ref = av_buffer_create((uint8_t *)picture->opaque, sizeof(int64_t), FFmpegDecoderVideo::freeBuffer, picture->buf[0], flags);
    picture->buf[0] = ref;

    return result;
}

void FFmpegDecoderVideo::freeBuffer(void *opaque, uint8_t *data)
{
    AVBufferRef *ref = (AVBufferRef *)opaque;
    av_buffer_unref(&ref);
    av_free(data);
}

} // namespace osgFFmpeg
