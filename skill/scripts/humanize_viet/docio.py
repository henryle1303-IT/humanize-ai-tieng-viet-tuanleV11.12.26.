"""Đọc văn bản từ .txt, .md, .docx (không cần thư viện ngoài) và .pdf (cần pdftotext)."""
import html, os, re, shutil, subprocess, zipfile

EXTS = (".txt", ".md", ".docx", ".pdf")


def read_docx(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
    paras = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        p = re.sub(r"<w:tab/>", "\t", p)
        p = re.sub(r"<w:br/>", "\n", p)
        t = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))
        paras.append(html.unescape(t))
    return "\n".join(x for x in paras if x.strip())


def read_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".pdf":
        if not shutil.which("pdftotext"):
            raise RuntimeError("Cần pdftotext để đọc PDF")
        return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    return open(path, encoding="utf-8", errors="ignore").read()


def collect(paths):
    """Danh sách (đường dẫn, văn bản) từ các file và thư mục (đệ quy)."""
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in sorted(files):
                    if f.lower().endswith(EXTS) and not f.startswith("~$"):
                        fp = os.path.join(root, f)
                        out.append((fp, read_text(fp)))
        elif os.path.isfile(p):
            out.append((p, read_text(p)))
    return [(p, t) for p, t in out if len(t.split()) >= 30]
