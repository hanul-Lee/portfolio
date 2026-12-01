// Chrome PDF의 링크와 그림을 보존하고, 프로젝트별 책갈피와 문서 정보를 정리한다.
// swift -module-cache-path /tmp/portfolio-swift-cache scripts/finalize-portfolio-pdf.swift RAW.pdf navigation.json FINAL.pdf
import Foundation
import PDFKit

struct Entry: Decodable {
    let page: Int
    let id: String
    let label: String
}

let args = CommandLine.arguments
guard args.count == 4 else { fatalError("Expected RAW.pdf navigation.json FINAL.pdf") }
let source = URL(fileURLWithPath: args[1])
let output = URL(fileURLWithPath: args[3])
guard source != output, let document = PDFDocument(url: source) else { fatalError("Cannot open source") }
let entries = try JSONDecoder().decode([Entry].self, from: Data(contentsOf: URL(fileURLWithPath: args[2])))
precondition(document.pageCount == entries.count, "Page count differs from navigation")

let root = PDFOutline()
var project: PDFOutline?
for entry in entries {
    let node = PDFOutline()
    node.label = entry.label
    let page = document.page(at: entry.page - 1)!
    node.destination = PDFDestination(page: page, at: CGPoint(x: 0, y: page.bounds(for: .mediaBox).maxY))
    if entry.id.hasPrefix("page-"), let parent = project {
        // 상세 페이지는 해당 프로젝트 아래에서 순서대로 탐색한다.
        node.label = entry.label.components(separatedBy: " — ").last ?? entry.label
        parent.insertChild(node, at: parent.numberOfChildren)
    } else {
        root.insertChild(node, at: root.numberOfChildren)
        project = entry.id.hasPrefix("project-") ? node : nil
    }
}
document.outlineRoot = root
var attributes = document.documentAttributes ?? [:]
attributes[PDFDocumentAttribute.titleAttribute] = "이한울 | UX/UI 디자인 포트폴리오"
attributes[PDFDocumentAttribute.authorAttribute] = "이한울"
attributes[PDFDocumentAttribute.subjectAttribute] = "모바일 앱·업무 서비스 UX/UI 디자인과 웹 퍼블리싱"
document.documentAttributes = attributes

// 저장 전후의 링크 목적지를 비교해 내부 이동과 외부 링크가 모두 유지되는지 확인한다.
func links(_ pdf: PDFDocument) -> [[String: String]] {
    var result: [[String: String]] = []
    for i in 0..<pdf.pageCount {
        let page = pdf.page(at: i)!
        let bounds = page.bounds(for: .mediaBox)
        precondition(abs(bounds.width / bounds.height - 16.0/9.0) < 0.001)
        for annotation in page.annotations where annotation.type == "Link" {
            precondition(bounds.insetBy(dx: -1, dy: -1).contains(annotation.bounds), "Link outside page")
            var record = ["source": String(i+1)]
            if let action = annotation.action as? PDFActionURL, let url = action.url {
                precondition(["https", "mailto", "tel"].contains(url.scheme ?? ""), "Unexpected external link")
                record["url"] = url.absoluteString
            } else if let destination = (annotation.action as? PDFActionGoTo)?.destination ?? annotation.destination,
                      let target = destination.page {
                let index = pdf.index(for: target)
                precondition(index >= 0 && index < pdf.pageCount, "Invalid target")
                record["target"] = String(index+1)
            } else { fatalError("Link has no destination on page \(i+1)") }
            result.append(record)
        }
    }
    return result
}
let before = links(document)
precondition(before.contains { $0["url"] == "mailto:hanul.designer@gmail.com" })
precondition(before.contains { $0["url"] == "tel:+821092718997" })
precondition(before.contains { $0["url"] == "https://apps.apple.com/kr/app/id6774541678" })
let contentsPage = entries.first { $0.id == "contents" }!.page
let contentsTargets = before.filter { $0["source"] == String(contentsPage) }.compactMap { $0["target"] }
for entry in entries where entry.id.hasPrefix("project-") || entry.id == "other" {
    precondition(contentsTargets.contains(String(entry.page)), "Contents missing project")
}
guard document.write(to: output), let saved = PDFDocument(url: output) else { fatalError("Cannot save/reopen PDF") }
precondition(links(saved) == before, "Link changed while saving")
precondition(saved.pageCount == entries.count)
precondition(saved.outlineRoot?.numberOfChildren == root.numberOfChildren)
let report: [String: Any] = [
    "pages": saved.pageCount, "links": before.count,
    "internalLinks": before.filter { $0["target"] != nil }.count,
    "externalLinks": before.filter { $0["url"] != nil }.count,
    "bookmarkSections": root.numberOfChildren, "bookmarks": entries.count,
    "contentsTargets": contentsTargets, "destinations": before,
]
try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
    .write(to: output.deletingLastPathComponent().appendingPathComponent("links-report.json"))
print("Verified \(saved.pageCount) pages, \(before.count) links, \(entries.count) bookmarks")
