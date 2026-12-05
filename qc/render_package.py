"""Render the submission reports and the five-slide presentation from QC results."""
import argparse
import json
import os
from pathlib import Path
import re
from xml.sax.saxutils import escape

from final_qc import read_csv
from prepare_package import TODO


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def read_md(path):
    return path.read_text(encoding='utf-8-sig')


def save(path, data):
    path.write_text(data.rstrip()+'\n',encoding='utf-8')


def table(header, rows):
    return '\n'.join(['| '+' | '.join(header)+' |',
                      '| '+' | '.join('---' for _ in header)+' |',
                      *('| '+' | '.join(map(str,r))+' |' for r in rows)])


def fmt(value):
    return f'{value:.3f}' if value is not None else 'không xác định'


def iaa_rows(iaa):
    for version, clips in iaa.items():
        for clip, result in clips.items():
            if 'missing' in result:
                yield (version,clip,'—',f"{TODO}: "+', '.join(result['missing']),'—','—','—','—')
                continue
            for pair, classes in result.items():
                for label, row in classes.items():
                    kappa = ', '.join(f"{k} {fmt(a['value'])} (n={a['n']})" for k,a in row['kappa'].items())
                    switch = '/'.join(str(n) for n in row['id_switch'].values())
                    flicker = '/'.join(str(len(n)) for n in row['flicker'].values())
                    yield version,clip,pair,label,fmt(row['f1']),fmt(row['polyline_mean_px']),kappa or '—',f'{switch}; {flicker}'


def overlap_summary(iaa, version):
    n = tp = switches = 0
    kappas = []
    for clip, results in iaa[version].items():
        if 'missing' in results:
            return f'{TODO}: bổ sung XML {version}', f'{TODO}: bổ sung XML {version}', f'{TODO}: bổ sung XML {version}'
        classes = results[f'{clip}_ann1/{clip}_ann2']
        for row in classes.values():
            tp += row['matched']
            n += row['a']+row['b']
            switches += sum(row['id_switch'].values())
            kappas.extend(r['value'] for r in row['kappa'].values() if r['value'] is not None)
    return fmt(2*tp/n if n else None),fmt(sum(kappas)/len(kappas) if kappas else None),str(switches)


def render(root, date):
    stats = read_json(root/'results/package_stats.json')
    ac = read_json(root/'results/prelabel_acceptance_c02.json')
    iaa = read_json(root/'results/iaa_video.json')
    gold = read_json(root/'results/gold_compare.json')
    judgement = gold['decision']
    forms = read_csv(root/'forms/change_requests.csv')
    optional = read_csv(root/'calibration/change_requests_DRAFT.csv')
    clips, frames = stats['clips'], stats['frames']
    q, src, w = (stats[k] for k in ('qc2','sources','working_qc'))
    names = {'keep':'Giữ','edit':'Sửa','merge':'Gộp vào ID khác','delete':'Xóa'}
    proportions = [(name,ac['counts'].get(key,0),f"{ac['rates'].get(key,0):.2f}%") for key,name in names.items()]
    model_rows = [(k,f"{r['completed']}/{r['expected']}",'hoàn tất' if r['status']=='ok' else 'lỗi')
                  for k,r in stats['models'].items()]
    missing_locations = {
        'road_curb': ['Mép dải phân cách trái f0–f19','Mép vỉa hè phải f0–f12'],
        'lane': ['Vạch L2 f0–f5'],
    }
    misses = []
    for entry in ac['edits']:
        label = entry['label']
        pool = missing_locations.get(label,[])
        misses.append((label,pool.pop(0) if pool else entry['where']))
    save(root/'prelabel_report.md', f"""# Pre-label · Round 1

Nguồn số liệu: `results/prelabel_acceptance_c02.json` và `results/package_stats.json`.

{table(('Mô hình','Frame hoàn tất','Trạng thái'),model_rows)}

c02 có {ac['total']} track trước khi gán và {ac['final_tracks']} track trong ann1. Round 1 dùng cùng đầu vào để đo khối lượng sửa và làm rõ ca khó. Kết quả có {ac['counts']['keep']} track giữ nguyên, {ac['counts']['merge']} track cần nối và {ac['missed']} ca bỏ sót, nên từng người phải rà lại toàn clip.

{table(('Thao tác','Track','Trên tổng track gốc'),proportions)}

Tỷ lệ bỏ sót trên số track gốc để tham chiếu là {ac['missed']}/{ac['total']} ({100*ac['missed']/ac['total']:.2f}%). Mẫu số này gồm cả track sai và track bị tách ID.

{table(('Lớp','Vị trí bỏ sót'),misses)}

{table(('Nhóm nhãn sai','Số track','Track'),[(k,len(v),', '.join(map(str,v))) for k,v in ac['error_groups'].items()])}

Chạy `python -X utf8 qc/prelabel_acceptance.py` và `python -X utf8 qc/prepare_package.py`.
""")
    taxonomy = [
        ('lane','Polyline','position, style, color, kind','Tim vạch làn'),
        ('road_curb','Polyline','—','Mép đường vật lý'),
        ('drivable','Polygon','area_type','Vùng xe có thể chạy'),
        ('traffic_light','BBox','color, type','Trạng thái tín hiệu'),
        ('traffic_sign','BBox','group','Nhóm biển báo'),
    ]
    v0path = root/'guideline_v0.md'
    track_table = table(('Lớp','Hình học','Thuộc tính','Lý do chọn','Track V4'),
                        [(*r,stats['class_tracks'].get(r[0],0)) for r in taxonomy])
    v0 = re.sub(r'(?s)<!-- TRACKS_START -->.*?<!-- TRACKS_END -->',
                lambda _: f"<!-- TRACKS_START -->\nSố track trên {clips} clip làm căn cứ chọn lớp.\n\n{track_table}\n<!-- TRACKS_END -->",
                read_md(v0path))
    save(v0path,v0)
    form_lines = [(r['cr_id'],r['status'],r['class_form_id'],r['coach_note']) for r in forms+optional]
    save(root/'changelog.md',f"""# Changelog v0 → v1

{table(('Mã nội bộ','Trạng thái','Mã lớp cấp','Kết quả'),form_lines)}

- CR-BTSD-01 bổ sung tiêu chí giữ ID.
- CR-BTSD-02 quy định nhãn của đèn vàng nhấp nháy.
- CR-BTSD-03 làm rõ các vật bị loại khỏi traffic_sign.
- CR-DAY20-02 làm rõ vùng drivable bị che. Form tùy chọn.
""")
    gold_rows = [(clip,k,fmt(v['f1_micro'])) for clip,entries in gold['clips'].items() for k,v in entries.items() if k!='missing']
    missing_gold = [(clip,f"{TODO}: "+', '.join(v['missing']),'—') for clip,v in gold['clips'].items() if v.get('missing')]
    save(root/'iaa_report.md',f"""# Đồng thuận người–người và team-gold

{table(('Round','Clip','Cặp','Lớp hoặc việc còn thiếu','F1','Lệch px','Kappa','ID switch A/B ; flicker A/B'),iaa_rows(iaa))}

{table(('Clip','Export so với team-gold','F1 micro'),gold_rows+missing_gold)}

Các cặp v0 trong bảng bao gồm bản rà kỹ thuật có chung đầu vào hoặc kế thừa ann1. Chỉ số thể hiện chênh lệch giữa các bản. Ghép từng frame, cùng lớp và một–một. Dùng IoU ≥ 0,5 cho box và polygon. Dùng khoảng cách hai chiều trung bình từ điểm lấy mẫu theo độ dài tới đường còn lại cho polyline, ngưỡng ≤ 5 px. Kappa tính trên nhãn ghép có thuộc tính ở cả hai bản. Kappa thiếu biến thiên được ghi không xác định.

ID switch đếm đổi ID ánh xạ qua hai frame liền nhau. Mỗi bản có hệ ID riêng. Flicker đánh dấu đổi thuộc tính khi thuộc tính tương ứng ở bản còn lại giữ nguyên. Reviewer cần xem ảnh để xác nhận biến động thực tế. So sánh Original–AutoFix lịch sử lưu ở `results/iaa/`.

Chạy `python -X utf8 qc/iaa_video.py` và `python -X utf8 qc/gold_compare.py`. Xem `results/iaa_video.json` và `results/gold_compare.json`.
""")
    prev, following = (overlap_summary(iaa,v) for v in ('v0','v1'))
    agreement = ' · '.join(f'{label} {a} → {b}' for label,a,b in zip(('F1','kappa','ID switch'),prev,following))
    checked = judgement['reviewed']
    errors = judgement['errors']
    errors_text = (f"lỗi nặng {errors.get('heavy',0)} · lỗi chính {judgement['major_rate']:.1%} · lỗi nhẹ {errors.get('minor',0)}"
                   if checked else f'{TODO}: ghi lỗi nặng, chính và nhẹ sau khi reviewer kiểm')
    qcd = f"QCD-25 thiếu {judgement['qcd25_missing']}, cần loại {judgement['qcd25_rejected']} · QCD-26 slide dùng chữ, {TODO}: rà ảnh form · QCD-27 đạt"
    risks = f"Hồ sơ nguồn thiếu ở {len(src['missing'])} clip. Có {q['recheck_pending']} dòng thuộc tính lịch sử còn chờ rà và {judgement['unresolved_cases']} ca chưa chốt."
    source_types = ', '.join(f'{v} {k}' for k,v in src['verified_types'].items()) or f'{TODO}: xác nhận loại nguồn'
    save(root/'decision.md', f"""Nhóm: Bộ Tứ Siêu Đẳng · Guideline: v1 dự thảo · Ngày: {date} · Dữ liệu: {clips} clip / {frames} frame ({source_types})<br>
Mẫu kiểm: {judgement['visual_reviewed']} đã rà ảnh · {checked}/60 nhãn được phân loại · {judgement['review_pending']} cần đối chiếu · {errors_text} · lỗi dữ liệu: {qcd}<br>
Đồng thuận ({len(stats['overlaps'])} overlap clip, v0 rà kỹ thuật): {agreement}<br>
Quyết định: {judgement['verdict']} · Lý do: {judgement['reason']}<br>
Rủi ro còn lại: {risks}

## Phụ lục

Mục 7 kiểm cỡ mẫu trước. Nếu đủ mẫu, kiểm lỗi nặng và diện thiếu thông tin QCD-25, rồi tỷ lệ lỗi chính trên 5%, rồi ca chờ coach. Cần xử lý nguồn không hợp lệ và hoàn thành các loại cảnh bắt buộc trước Release. F1 team-gold phục vụ chấm điểm.

F1 trong memo là micro-F1 gộp lớp và clip của cặp ann1–ann2. Kappa là trung bình các giá trị xác định. ID switch cộng hai chiều. Nguồn: `results/gold_compare.json`, `results/iaa_video.json`, `results/package_stats.json`. Tạo lại bằng `python -X utf8 qc/render_package.py --date {date}`.
""")
    by_class = ', '.join(f'{k} {v}' for k,v in q['by_class'].items())
    std = stats['standard_source_candidates']
    src_line = f"Thiếu hồ sơ nguồn ở {len(src['missing'])}/{clips} clip."
    source_provenance = (
        f"Hoàng Kim Chi kiểm tra {std} video ứng viên dùng Standard YouTube License. "
        "Mục 3 của đề yêu cầu nguồn hợp lệ. Cần loại các nguồn này và đối chiếu URL với clip trước khi cập nhật sổ nguồn."
    )
    c8 = stats['clip_tracks']['c08']
    save(root/'final_report.md',f"""# Báo cáo Lab Day 20 Road/SVM · Bộ Tứ Siêu Đẳng

**{judgement['verdict']}.** {judgement['reason']} [Memo](decision.md).

## Dữ liệu và phân nhóm

Có {clips} clip và {frames} JPG đã kiểm chiều rộng, thứ tự và SHA-256. QCD-27 đạt trên `frames_std/`. Xem `rename_map.csv` và `frame_map_assigned.csv`. Overlap là c02 và c08. c08 có {c8['lane']} track lane, {c8['road_curb']} road_curb và {c8.get('traffic_light',0)} đèn, {c8.get('traffic_sign',0)} biển. Ở c08 f9 và f16, vạch mòn và có xe che. Xem bằng chứng ở cột note trong sources.csv.

{src_line} {source_provenance} `start_time` dạng hh:mm:ss, tính từ chỉ số frame gốc với giả định trích 5 fps. Xem `sources.csv` và bảng thiếu cảnh.

{table(('Cảnh','Đã xác minh','Yêu cầu','Thiếu'),[(r['scene'],r['verified'],r['required'],r['short']) for r in src['scenes']])}

## Nhãn, đồng thuận và thay đổi

c02 ann1 giữ {ac['counts']['keep']}, sửa {ac['counts']['edit']}, gộp {ac['counts']['merge']}, xóa {ac['counts']['delete']} trên {ac['total']} track. Nhật ký ghi {ac['missed']} ca bỏ sót. [Pre-label](prelabel_report.md).

{len(forms)} form chính chờ quy trình duyệt. Có {judgement['pending_forms']} form chưa có quyết định và {judgement['unresolved_cases']} ca chưa chốt. Xem [form](forms/) và [đồng thuận v0/v1, team-gold](iaa_report.md).

Các thay đổi c02 và hai phương án c08 nằm trong [bản rà overlap](cvat_export/review/). Theo Hoàng Kim Chi, cả 4 thành viên đã tham gia gán độc lập và thống nhất gold cho c02 và c08. Chỉ số v0 phản ánh đối chiếu các lượt rà kỹ thuật. Hai lượt c08 dùng cùng bản làm việc, và lượt thứ hai của c02 dựa trên ann1.

## Kiểm chất lượng

Working labels có {w['observations']} lượt nhãn visible và {w['errors']} lỗi tự động. V4 có {w['original_geometry_errors']} bản ghi `INVALID_GEOMETRY`. Căn cứ: `results/final_qc/findings.csv` và `results/package_stats.json`.

QC2 mẫu mới: {q['sampled']} nhãn từ {len(stats['private_clips'])} clip riêng. Seed {q['seed']}. Phân lớp: {by_class}. Đã rà ảnh {judgement['visual_reviewed']}/{q['sampled']} dòng. Kết luận QC2: cần sửa nhãn. Trong {checked} dòng có {judgement['qc2_verdicts'].get('PASS',0)} PASS, {judgement['qc2_verdicts'].get('FAIL',0)} FAIL và {judgement['review_pending']} REVIEW. Có {errors.get('major',0)} lỗi chính trên {checked} nhãn ({judgement['major_rate']:.1%}), vượt ngưỡng 5%. Mã LOCAL dùng để phân loại tạm vì chưa có bảng mã chi tiết của phiếu lớp. Phiếu lịch sử có {q['historical']} dòng. Lọc được {q['recheck']} dòng từng ghi PASS với thuộc tính mặc định. Còn {q['recheck_pending']} dòng lịch sử chờ rà. Xem `results/qc2_recheck.csv`. Tại c05 f5 track 19, ảnh đã được đối chiếu là đèn xanh, XML ghi unknown.

Nhật ký chỉnh hình học nằm ở `results/final_qc/geometry_fix_log.csv`. Các cờ V4 là tín hiệu kiểm tra. Một track có thể nhận nhiều cờ.

{table(('Cờ V4','Số dòng'),stats['historical_flags'].items())}

## Tái lập số liệu

```powershell
python -X utf8 qc/prepare_package.py
python -X utf8 qc/prelabel_acceptance.py
python -X utf8 qc/iaa_video.py
python -X utf8 qc/gold_compare.py
python -X utf8 qc/render_package.py --date {date}
python -X utf8 qc/validate_package.py
```

Nguồn trực tiếp: `results/package_stats.json`, `results/source_scene_gaps.csv`, `results/prelabel_acceptance_c02.json`, `results/iaa_video.json` và `results/gold_compare.json`. [Việc cần người làm](TODO_NGUOI.md).
""")
    roles = read_md(root/'cvat_export/README.md').split('## Phân vai',1)[1].strip().splitlines()
    assignment = roles[0]
    roles = [tuple(c.strip() for c in line.strip('|').split('|'))
             for line in roles if re.match(r'^\| (?!Người |---)',line)]
    topics = ('Giữ ID','Vàng nhấp nháy','Vật không phải biển')
    form_updates = [f"{r['cr_id']} · {topic} · {r['status']} · {r['class_form_id']}"
                    for topic,r in zip(topics,forms)]
    slides = [
        ('Dữ liệu và pre-label', [
            f'{clips} clip / {frames} frame · overlap c02 và c08',
            src_line,
            'Cảnh đã xác minh: '+', '.join(f"{r['verified']}/{r['required']} {r['scene']}" for r in src['scenes']),
            'Mô hình: '+', '.join(f'{name} {count}' for name,count,_ in model_rows),
            f"c02 · {ac['total']} track gốc / {ac['final_tracks']} track ann1",
            *[f'{n}: {c} track ({p})' for n,c,p in proportions],
        ], 'results/package_stats.json · results/prelabel_acceptance_c02.json'),
        ('Phân công gán và rà', [
            assignment,
            *[f'{name} · {first} · {second}' for name,first,second in roles],
            'Chỉ số trong gói hiện phản ánh đối chiếu kỹ thuật.',
        ], 'TODO_NGUOI.md · cvat_export/README.md'),
        ('Đồng thuận v0 → v1', [
            f'{len(stats["overlaps"])} overlap clip · v0 là đối chiếu kỹ thuật',
            *[f'{label}: {a} → {b}' for label,a,b in zip(('F1','Kappa','ID switch'),prev,following)],
            'Lệch polyline và flicker theo lớp: xem bảng chi tiết trong iaa_report.md.',
        ], 'results/iaa_video.json · iaa_report.md'),
        ('Hai ca khó và form', [
            'c02 track 24, f7–f8 · Box biển P.102 lệch. Cần chỉnh tay.',
            'c02 track 80, f9–f19 · Khối sáng xa. Cần xác nhận cùng đèn.',
            *form_updates,
        ], 'edge_cases.csv · forms/change_requests.csv'),
        ('Quyết định và bài học', [
            f'{judgement["verdict"]} · {judgement["reason"]}',
            f"{judgement['visual_reviewed']}/{q['sampled']} nhãn private đã rà ảnh · {judgement['review_pending']} dòng cần đối chiếu.",
            f"{q['recheck']} dòng QC2 cũ cần rà lại thuộc tính mặc định.",
            'Bài học: kiểm thuộc tính trên ảnh trước khi ký PASS.',
            'Ví dụ c05 f5 track 19: ảnh là đèn xanh, XML ghi unknown.',
        ], 'results/gold_compare.json · results/qc2_recheck.csv'),
    ]
    return slides


def fonts(directory):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    regular = next((directory/name for name in ('arial.ttf','DejaVuSans.ttf') if (directory/name).is_file()),None)
    if regular is None:
        raise ValueError('Cần font Arial hoặc DejaVuSans có tiếng Việt. Dùng --font-dir.')
    bold = directory/('arialbd.ttf' if regular.name=='arial.ttf' else 'DejaVuSans-Bold.ttf')
    pdfmetrics.registerFont(TTFont('Lab',str(regular)))
    pdfmetrics.registerFont(TTFont('LabBold',str(bold)))


def pdf_guideline(path, content):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    style = ParagraphStyle('body',fontName='Lab',fontSize=9.5,leading=14.5,spaceAfter=8,
                           textColor=colors.HexColor('#263747'))
    title = ParagraphStyle('title',parent=style,fontName='LabBold',fontSize=19,leading=24,spaceAfter=14)
    section = ParagraphStyle('section',parent=style,fontName='LabBold',fontSize=13,leading=17)
    story = []
    cells = []
    for line in content.splitlines()+['']:
        if line.startswith('|'):
            row = [c.strip() for c in line.strip('|').split('|')]
            if not all(c == '---' for c in row):
                cells.append([Paragraph(escape(c),style) for c in row])
            continue
        if cells:
            t = Table(cells,colWidths=[80,70,142,142,65],repeatRows=1)
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DCEEF2')),
                                   ('VALIGN',(0,0),(-1,-1),'TOP'),
                                   ('LINEBELOW',(0,0),(-1,-1),.25,colors.HexColor('#CCD8DD'))]))
            story.extend((t,Spacer(1,10)))
            cells = []
        if not line or line.startswith('<!--'):
            continue
        heading = title if line.startswith('# ') else section if line.startswith('## ') else style
        line = re.sub(r'^#{1,2} ','',line).replace('**','').replace('`','')
        story.append(Paragraph(escape(line),heading))
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=40,
                      bottomMargin=40,title=content.splitlines()[0].lstrip('# ')).build(story)


def pdf_slides(path, slides):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen.canvas import Canvas
    pdf = Canvas(str(path),pagesize=(960,540),invariant=1)
    pdf.setTitle('Lab Day 20 · Road/SVM')
    from reportlab.platypus import Paragraph
    navy, ink, teal = map(colors.HexColor,('#132B3B','#253D4A','#136C73'))
    for i,(title,rows,source) in enumerate(slides,1):
        pdf.setFillColor(colors.HexColor('#F6FAFA'))
        pdf.rect(0,0,960,540,fill=1,stroke=0)
        pdf.setFillColor(navy)
        pdf.rect(0,401,960,139,fill=1,stroke=0)
        pdf.setFillColor(colors.HexColor('#9CE0DC'))
        pdf.setFont('LabBold',13)
        pdf.drawString(52,498,'LAB DAY 20  ·  BỘ TỨ SIÊU ĐẲNG')
        pdf.setFillColor(colors.white)
        pdf.setFont('LabBold',31)
        pdf.drawString(52,445,title)
        y = 380
        for j,line in enumerate(rows):
            p = Paragraph(escape(line),ParagraphStyle('row',fontName='LabBold' if j==0 else 'Lab',
                          fontSize=15,leading=20,textColor=ink))
            _,h = p.wrap(824,400)
            height = h+12
            pdf.setFillColor(colors.white if j%2 else colors.HexColor('#E5F2F2'))
            pdf.roundRect(52,y-height,856,height-2,5,fill=1,stroke=0)
            p.drawOn(pdf,68,y-height+5)
            y -= height+4
        if y<52:
            raise ValueError(f'Slide {i} vượt chiều cao nội dung')
        pdf.setFont('Lab',11)
        pdf.setFillColor(teal)
        pdf.drawString(52,29,source)
        pdf.drawRightString(906,29,f'{i} / {len(slides)}')
        pdf.showPage()
    pdf.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--date',required=True)
    parser.add_argument('--font-dir',type=Path,default=(Path(os.environ['WINDIR'])/'Fonts'
                        if 'WINDIR' in os.environ else Path('/usr/share/fonts/truetype/dejavu')))
    args = parser.parse_args()
    fonts(args.font_dir)
    slides = render(args.root,args.date)
    for v in ('v0','v1'):
        pdf_guideline(args.root/f'guideline_{v}.pdf',read_md(args.root/f'guideline_{v}.md'))
    pdf_slides(args.root/'present.pdf',slides)


if __name__ == '__main__':
    main()

