
#ifndef HEADER_GUARD_OSGFFMPEG_FFMPEG_IMAGE_STREAM_H
#define HEADER_GUARD_OSGFFMPEG_FFMPEG_IMAGE_STREAM_H

#include "FFmpegDecoder.hpp"
#include "MessageQueue.hpp"

#include <osg/ImageStream>

#include <OpenThreads/Condition>
#include <OpenThreads/Thread>

namespace osgFFmpeg
{

    template <class T>
    class MessageQueue;
    
    class FFmpegParameters;

    class FFmpegImageStream : public osg::ImageStream, public OpenThreads::Thread
    {
    public:

        FFmpegImageStream();
        FFmpegImageStream(const FFmpegImageStream & image, const osg::CopyOp & copyop = osg::CopyOp::SHALLOW_COPY);

        META_Object(osgFFmpeg, FFmpegImageStream);

        bool open(const std::string & filename, FFmpegParameters* parameters);

        virtual void play();
        virtual void pause();
        virtual void rewind();
        virtual void seek(double time);
        virtual void quit(bool waitForThreadToExit = true);

        virtual void setVolume(float volume);
        virtual float getVolume() const;

        virtual double getCreationTime() const;
        virtual double getLength() const;
        virtual double getReferenceTime () const; 
        virtual double getCurrentTime() const;
        virtual double getFrameRate() const;

        virtual bool isImageTranslucent() const;

    private:

        enum CommandType
        {
            CMD_PLAY,
            CMD_PAUSE,
            CMD_STOP,
            CMD_REWIND,
            CMD_SEEK
        };

        // A seek target travels WITH its command. It used to be a plain member written
        // by the caller thread and read by the stream thread - a data race, and two
        // seeks issued back to back silently collapsed into the last one.
        struct Command
        {
            Command() : type(CMD_PLAY), argument(0.0) {}
            Command(CommandType type_, double argument_)
                : type(type_), argument(argument_) {}
            CommandType type;
            double      argument;
        };

        typedef MessageQueue<Command> CommandQueue;
        typedef OpenThreads::Mutex Mutex;
        typedef OpenThreads::Condition Condition;

        virtual ~FFmpegImageStream();
        virtual void run();
        virtual void applyLoopingMode();

        bool handleCommand(Command cmd);

        void cmdPlay();
        void cmdPause();
        void cmdRewind();
        void cmdSeek(double time);

        static void publishNewFrame(const FFmpegDecoderVideo &, void * user_data);

        osg::ref_ptr<FFmpegDecoder>    m_decoder;
        CommandQueue *    m_commands;

        Mutex            m_mutex;
        Condition        m_frame_published_cond;
        bool             m_frame_published_flag;

        osg::Timer_t _lastUpdateTS;     ///< Timestamp for last frame update
    };

}



#endif // HEADER_GUARD_OSGFFMPEG_FFMPEG_IMAGE_STREAM_H
