import Cocoa
import WebKit
import PDFKit
let args=CommandLine.arguments
let input=URL(fileURLWithPath:args[1]); let output=URL(fileURLWithPath:args[2])
let PW:CGFloat=794, PH:CGFloat=1123
let js=try! String(contentsOfFile:args[3])
final class D:NSObject,WKNavigationDelegate{
  let w:WKWebView; let win:NSWindow
  override init(){
    w=WKWebView(frame:NSRect(x:0,y:0,width:PW,height:PH),configuration:WKWebViewConfiguration())
    win=NSWindow(contentRect:NSRect(x:0,y:0,width:PW,height:PH),styleMask:[.borderless],backing:.buffered,defer:false)
    win.contentView=w; super.init(); w.navigationDelegate=self
  }
  func webView(_ webView:WKWebView,didFinish navigation:WKNavigation!){
    DispatchQueue.main.asyncAfter(deadline:.now()+1.0){
      self.w.evaluateJavaScript(js){res,err in
        if let e=err{print("js error:",e);exit(2)}
        let n=(res as? NSNumber)?.intValue ?? 0
        print("pages:",n)
        let doc=PDFDocument(); self.render(0,n,doc)
      }
    }
  }
  func render(_ i:Int,_ n:Int,_ doc:PDFDocument){
    if i>=n{ doc.write(to:output); print("done"); exit(0) }
    let cfg=WKPDFConfiguration(); cfg.rect=CGRect(x:0,y:CGFloat(i)*PH,width:PW,height:PH)
    w.createPDF(configuration:cfg){ r in
      if case .success(let data)=r, let d=PDFDocument(data:data), let p=d.page(at:0){ doc.insert(p,at:doc.pageCount) }
      else { print("page fail",i) }
      self.render(i+1,n,doc)
    }
  }
}
let app=NSApplication.shared; app.setActivationPolicy(.prohibited)
let d=D(); d.w.loadFileURL(input,allowingReadAccessTo:input.deletingLastPathComponent())
app.run()
