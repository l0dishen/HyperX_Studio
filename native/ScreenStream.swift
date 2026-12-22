import Foundation
import CoreMedia
import CoreVideo
import ScreenCaptureKit

final class ScreenStreamHandler: NSObject, SCStreamOutput {
    func stream(
        _ stream: SCStream,
        didOutputSampleBuffer sampleBuffer: CMSampleBuffer,
        of type: SCStreamOutputType
    ) {
        guard type == .screen,
              sampleBuffer.isValid,
              let pixelBuffer = CMSampleBufferGetImageBuffer(sampleBuffer),
              CVPixelBufferGetPixelFormatType(pixelBuffer) == kCVPixelFormatType_32BGRA,
              CVPixelBufferGetWidth(pixelBuffer) == 320,
              CVPixelBufferGetHeight(pixelBuffer) == 180 else { return }

        CVPixelBufferLockBaseAddress(pixelBuffer, .readOnly)
        defer { CVPixelBufferUnlockBaseAddress(pixelBuffer, .readOnly) }

        guard let base = CVPixelBufferGetBaseAddress(pixelBuffer) else { return }
        let bytesPerRow = CVPixelBufferGetBytesPerRow(pixelBuffer)
        let pixelBytesPerRow = 320 * 4

        // stdout is a binary frame channel: 320 * 180 * 4 bytes per frame.
        // No print statements in this process during streaming.
        var bytes = Data(capacity: pixelBytesPerRow * 180)
        for row in 0..<180 {
            bytes.append(
                base.advanced(by: row * bytesPerRow)
                    .assumingMemoryBound(to: UInt8.self),
                count: pixelBytesPerRow
            )
        }
        FileHandle.standardOutput.write(bytes)
    }
}
