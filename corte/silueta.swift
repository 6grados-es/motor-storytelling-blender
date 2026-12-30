// Silueta y cara de cada fotograma con Vision (macOS): silueta <video> <salida.gray> <cara.txt>. Lo compila y lo llama prepara.py.
import Foundation; import AVFoundation; import Vision; import CoreImage
let a=CommandLine.arguments; let asset=AVURLAsset(url:URL(fileURLWithPath:a[1]))
let tr=asset.tracks(withMediaType:.video)[0]; let rd=try! AVAssetReader(asset:asset)
let o=AVAssetReaderTrackOutput(track:tr,outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]); rd.add(o); rd.startReading()
let W=540,H=960; let ctx=CIContext(); FileManager.default.createFile(atPath:a[2],contents:nil); let fh=FileHandle(forWritingAtPath:a[2])!
var caras=""; let rq=VNGeneratePersonSegmentationRequest(); rq.qualityLevel = .accurate; rq.outputPixelFormat=kCVPixelFormatType_OneComponent8
let rf=VNDetectFaceRectanglesRequest(); let sh=VNSequenceRequestHandler()
while let s=o.copyNextSampleBuffer(), let pb=CMSampleBufferGetImageBuffer(s) { autoreleasepool{
 let src=CIImage(cvPixelBuffer:pb); let k=1080.0/src.extent.width
 let sm=src.transformed(by:CGAffineTransform(scaleX:k,y:k)); var pq:CVPixelBuffer?; CVPixelBufferCreate(nil,1080,1920,kCVPixelFormatType_32BGRA,[kCVPixelBufferIOSurfacePropertiesKey:[:]] as CFDictionary,&pq); ctx.render(sm,to:pq!)
 try! sh.perform([rq,rf],on:pq!); let m=rq.results!.first!.pixelBuffer; let ci=CIImage(cvPixelBuffer:m)
 let c2=ci.transformed(by:CGAffineTransform(scaleX:Double(W)/ci.extent.width,y:Double(H)/ci.extent.height))
 var buf=[UInt8](repeating:0,count:W*H); ctx.render(c2,toBitmap:&buf,rowBytes:W,bounds:CGRect(x:0,y:0,width:W,height:H),format:.R8,colorSpace:nil); fh.write(Data(buf))
 if let f=(rf.results ?? []).max(by:{$0.boundingBox.width<$1.boundingBox.width}) {let b=f.boundingBox; caras+="\(b.minX) \(1-b.maxY) \(b.maxX) \(1-b.minY)\n"} else {caras+="\n"} } }
try! caras.write(toFile:a[3],atomically:true,encoding:.utf8)
