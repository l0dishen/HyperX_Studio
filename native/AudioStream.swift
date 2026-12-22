
import Foundation
import ScreenCaptureKit
import CoreMedia
import Accelerate
import AudioToolbox

final class AudioStreamHandler: NSObject, SCStreamOutput {



    func stream(
        _ stream: SCStream,
        didOutputSampleBuffer sampleBuffer: CMSampleBuffer,
        of type: SCStreamOutputType
    ) {
        guard type == .audio,
              sampleBuffer.isValid,
              let format = CMSampleBufferGetFormatDescription(sampleBuffer),
              let audioFormat = CMAudioFormatDescriptionGetStreamBasicDescription(format)
        else {
            return
        }

        // Check audio format
        let sampleCount = CMSampleBufferGetNumSamples(sampleBuffer)

        guard sampleCount > 0 else { return }

        // Create an audio buffer list
        let channelCount = Int(audioFormat.pointee.mChannelsPerFrame)

        let bufferList = AudioBufferList.allocate(
            maximumBuffers: max(channelCount, 1)
        )

        defer {
            free(bufferList.unsafeMutablePointer)
        }

        var blockBuffer: CMBlockBuffer?

        let status = CMSampleBufferGetAudioBufferListWithRetainedBlockBuffer(
            sampleBuffer,
            bufferListSizeNeededOut: nil,
            bufferListOut: bufferList.unsafeMutablePointer,
            bufferListSize: MemoryLayout<AudioBufferList>.size
                + (bufferList.count - 1) * MemoryLayout<AudioBuffer>.stride,
            blockBufferAllocator: kCFAllocatorDefault,
            blockBufferMemoryAllocator: kCFAllocatorDefault,
            flags: 0,
            blockBufferOut: &blockBuffer
        )

        guard status == noErr else { return }

        for buffer in bufferList {
            guard let data = buffer.mData else { continue }

            let samples = data.assumingMemoryBound(to: Float.self)
            let count = Int(buffer.mDataByteSize) / MemoryLayout<Float>.size

            guard count > 0 else { continue }

            var rms: Float = 0

            vDSP_rmsqv(samples, 1, &rms, vDSP_Length(count))



            let header: [UInt32] = [
                UInt32(buffer.mDataByteSize).littleEndian,
                UInt32(audioFormat.pointee.mSampleRate).littleEndian,
                UInt32(buffer.mNumberChannels).littleEndian
            ]

            // Send the packet header first
            header.withUnsafeBytes { bytes in
                _ = fwrite(bytes.baseAddress, 1, bytes.count, stdout)
            }

            // Send the audio samples
            let bytesWritten = fwrite(
                samples,
                1,
                Int(buffer.mDataByteSize),
                stdout
            )

            if bytesWritten != Int(buffer.mDataByteSize) {
                fputs("Audio pipe write failed.\n", stderr)
            }

            fflush(stdout)
        }
    }
}
