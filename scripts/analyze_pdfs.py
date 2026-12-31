import json
import re
from pathlib import Path
import fitz

SCRATCH_DIR = Path(r"C:\Users\Dhanlaxmi\.gemini\antigravity\brain\0de4df96-579b-4432-ab6b-c5b2a17ca2d3\scratch")
VERIFIED_JSON = SCRATCH_DIR / "verified_papers.json"
ANALYZED_JSON = SCRATCH_DIR / "analyzed_papers.json"

MODEL_PATTERNS = [
    ("YOLOv11", r"\byolo\s*v?11\b"),
    ("YOLOv10", r"\byolo\s*v?10\b"),
    ("YOLOv9", r"\byolo\s*v?9\b"),
    ("YOLOv8", r"\byolo\s*v?8\b"),
    ("YOLOv7", r"\byolo\s*v?7\b"),
    ("YOLOv5", r"\byolo\s*v?5\b"),
    ("YOLOv4/v3", r"\byolo\s*v?[34]\b"),
    ("YOLO", r"\byolo\b"),
    ("Vision Transformer (ViT)", r"\bvision transformer|\bvit\b"),
    ("Swin Transformer", r"\bswin\b"),
    ("EfficientNet", r"\befficientnet\w*\b"),
    ("MobileNet", r"\bmobilenet\w*\b"),
    ("DenseNet", r"\bdensenet\w*\b"),
    ("ResNet", r"\bresnet\w*\b"),
    ("VGG16/19", r"\bvgg\s*-?\s*(?:16|19)?\b"),
    ("Inception/Xception", r"\binception\w*|\bxception\b"),
    ("SqueezeNet", r"\bsqueezenet\b"),
    ("ShuffleNet", r"\bshufflenet\b"),
    ("AlexNet", r"\balexnet\b"),
    ("U-Net", r"\bu-?net\b"),
    ("Mask R-CNN / Faster R-CNN", r"\b(?:mask|faster)\s*r-?cnn\b"),
    ("Grad-CAM / XAI", r"\bgrad-?cam\b|\bexplainable ai\b|\bxai\b|\bshap\b|\blime\b"),
    ("Attention Mechanism", r"\battention\b|\bcbam\b|\bse-block\b|\bsqueeze-and-excitation\b"),
    ("Transfer Learning", r"\btransfer learning\b"),
    ("Custom CNN", r"\bcnn\b|\bconvolutional neural network\b"),
    ("SVM", r"\bsvm\b|\bsupport vector machine\b"),
    ("Random Forest", r"\brandom forest\b"),
    ("KNN", r"\bknn\b|\bk-nearest\b"),
    ("Decision Tree / XGBoost", r"\bxgboost\b|\bdecision tree\b"),
    ("LSTM / RNN", r"\blstm\b|\brnn\b"),
]

DISEASE_PATTERNS = [
    ("Black Sigatoka", r"\bblack sigatoka\b|\bsigatoka\b"),
    ("Yellow Sigatoka", r"\byellow sigatoka\b"),
    ("Cordana Leaf Spot", r"\bcordana\b"),
    ("Pestalotiopsis", r"\bpestalotiopsis\b"),
    ("Fusarium Wilt / Panama", r"\bfusarium\b|\bpanama disease\b"),
    ("Bunchy Top (BBTV)", r"\bbunchy top\b|\bbbtv\b"),
    ("Bacterial Wilt / Xanthomonas", r"\bxanthomonas\b|\bbacterial wilt\b|\bbxw\b"),
    ("Moko Disease", r"\bmoko\b"),
    ("Anthracnose", r"\banthracnose\b"),
    ("Leaf Spot / Blight", r"\bleaf spot\b|\bblight\b"),
    ("Mosaic Virus", r"\bmosaic\b|\bbmv\b"),
]

DATASET_PATTERNS = [
    ("BananaLSD", r"\bbananalsd\b"),
    ("PlantVillage", r"\bplant\s*village\b"),
    ("Kaggle", r"\bkaggle\b"),
    ("Mendeley Data", r"\bmendeley\b"),
    ("Roboflow", r"\broboflow\b"),
    ("Makerere / Uganda Field", r"\bmakerere\b|\buganda\b"),
    ("PlantDoc", r"\bplantdoc\b"),
    ("GitHub / Public Repo", r"\bgithub\b"),
    ("Field / Primary Collected", r"\bfield images\b|\bcollected from\b|\breal-world images\b|\bsmartphone camera\b|\bprimary dataset\b"),
]


def clean_ws(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def extract_sentences(text: str, keywords: list[str], max_sents: int = 3, min_len: int = 45, max_len: int = 300) -> list[str]:
    sents = re.split(r"(?<=[.!?])\s+", clean_ws(text))
    hits = []
    seen = set()
    for s in sents:
        sl = s.lower()
        if min_len <= len(s) <= max_len and any(k in sl for k in keywords):
            key = sl[:60]
            if key not in seen:
                seen.add(key)
                hits.append(s)
        if len(hits) >= max_sents:
            break
    return hits


def analyze_one(rec: dict) -> dict:
    path = Path(rec["local_path"])
    full_text = ""
    front_text = ""
    tail_text = ""
    try:
        doc = fitz.open(str(path))
        n = len(doc)
        parts = []
        for i in range(n):
            if i < 10 or i >= n - 3:
                t = doc[i].get_text("text") or ""
                parts.append(t)
                if i < 2:
                    front_text += t + "\n"
                if i >= max(0, n - 4):
                    tail_text += t + "\n"
        doc.close()
        full_text = "\n".join(parts)
    except Exception as e:
        full_text = rec.get("abstract") or ""
        print(f"  [Warn] Failed text extraction for {rec['id']}: {e}")

    combined = f"{rec.get('title','')}\n{rec.get('abstract','')}\n{full_text}"
    cl = combined.lower()

    models = [name for name, pat in MODEL_PATTERNS if re.search(pat, cl)]
    diseases = [name for name, pat in DISEASE_PATTERNS if re.search(pat, cl)]
    datasets_src = [name for name, pat in DATASET_PATTERNS if re.search(pat, cl)]

    # Extract image counts
    img_counts = []
    for m in re.finditer(r"\b(\d{1,3}(?:,\d{3})+|\d{3,6})\s*(?:\+\s*)?(?:banana\s*)?(?:leaf\s*)?(?:images|photographs|samples|photos)\b", cl):
        raw = m.group(1).replace(",", "")
        try:
            val = int(raw)
            if 50 <= val <= 500000:
                img_counts.append(m.group(0))
        except ValueError:
            pass
    # Unique sample counts preserving order
    uniq_counts = []
    for c in img_counts:
        if c not in uniq_counts:
            uniq_counts.append(c)
        if len(uniq_counts) >= 3:
            break

    dataset_summary = []
    if datasets_src:
        dataset_summary.append("Sources: " + ", ".join(datasets_src[:4]))
    if uniq_counts:
        dataset_summary.append("Scale: " + "; ".join(uniq_counts[:2]))
    dataset_str = " | ".join(dataset_summary) if dataset_summary else "Not explicitly named in extracted text (verify in PDF)"

    # Extract accuracy / metrics
    metric_hits = []
    for pat, label in [
        (r"accuracy\s*(?:of|:|=|reached|achieved|was|is)?\s*(\d{2,3}(?:\.\d{1,2})?\s*%)", "Accuracy"),
        (r"(\d{2,3}(?:\.\d{1,2})?\s*%)\s*accuracy", "Accuracy"),
        (r"f1(?:-score)?\s*(?:of|:|=)?\s*(\d{2,3}(?:\.\d{1,2})?\s*%)", "F1"),
        (r"map(?:@0?\.5)?\s*(?:of|:|=)?\s*(\d{2,3}(?:\.\d{1,2})?\s*%)", "mAP"),
        (r"precision\s*(?:of|:|=)?\s*(\d{2,3}(?:\.\d{1,2})?\s*%)", "Precision"),
        (r"recall\s*(?:of|:|=)?\s*(\d{2,3}(?:\.\d{1,2})?\s*%)", "Recall"),
    ]:
        m = re.search(pat, cl)
        if m:
            val_num = float(m.group(1).replace("%", "").strip())
            if 40.0 <= val_num <= 100.0:
                metric_hits.append(f"{label}: {m.group(1).replace(' ', '')}")
    # Dedup keeping order
    metrics_str = ", ".join(dict.fromkeys(metric_hits))

    # Extract recommendation / deployment flags
    has_rec = bool(re.search(r"\brecommendation|\badvisory|\btreatment|\bfungicide|\bpesticide|\bremedy|\bdecision support|\bcontrol measure|\bmanagement practice", cl))
    has_mobile = bool(re.search(r"\bandroid|\bflutter|\bmobile app|\bsmartphone app|\bweb app|\bflask|\bdjango|\bstreamlit|\bgradio|\breact\b", cl))
    has_xai = bool(re.search(r"\bgrad-?cam\b|\bexplainable\b|\bxai\b|\bshap\b|\blime\b|\bsaliency\b", cl))
    has_sev = bool(re.search(r"\bseverity\b|\blesion area\b|\binfection percentage\b|\bdisease\s+stage\b|\bsegmentation\b", cl))
    is_review = bool(re.search(r"\breview\b|\bsurvey\b|\bsystematic\b|\bmeta-analysis\b|\bscientometric\b", (rec.get("title") or "").lower()))

    # Category assignment
    tl = (rec.get("title") or "").lower()
    if is_review:
        category = "Review / Survey Paper"
    elif re.search(r"\brecommendation|\badvisory|\btreatment|\bdecision support|\bexpert system", tl) or (has_rec and has_mobile):
        category = "Detection + Recommendation / Mobile Advisory"
    elif any(k in models for k in ["YOLOv11", "YOLOv10", "YOLOv9", "YOLOv8", "YOLOv7", "YOLOv5", "YOLOv4/v3", "YOLO", "Mask R-CNN / Faster R-CNN"]):
        category = "Object Detection (YOLO / R-CNN)"
    elif any(k in models for k in ["Vision Transformer (ViT)", "Swin Transformer", "Attention Mechanism"]) and not is_review:
        category = "Transformer / Attention / Hybrid"
    elif has_xai or has_sev:
        category = "Explainable AI / Severity / Segmentation"
    elif has_mobile:
        category = "Mobile / Web / Edge Deployment"
    else:
        category = "CNN / Transfer Learning Classification"

    # Extract key findings sentences
    finding_sents = extract_sentences(
        rec.get("abstract") or full_text[:4000],
        ["achiev", "outperform", "result", "accuracy", "propos", "demonstrat", "f1", "map", "showed"],
        max_sents=2
    )
    findings = " ".join(finding_sents) if finding_sents else (rec.get("abstract") or "")[:360]
    if metrics_str and metrics_str.split(",")[0] not in findings:
        findings = f"[{metrics_str}] {findings}"

    # Extract real limitation / future work sentences from PDF tail
    lim_sents = extract_sentences(
        tail_text + " " + (rec.get("abstract") or ""),
        ["limitation", "limited", "future work", "future research", "drawback", "challenge", "small dataset", "class imbalance", "real-world", "lighting", "background", "generaliz"],
        max_sents=2
    )

    limitations = " ".join(lim_sents) if lim_sents else ""
    if not limitations:
        parts_lim = []
        if not has_mobile:
            parts_lim.append("No mobile/field-ready farmer deployment evaluated in the extracted study.")
        if not has_rec:
            parts_lim.append("Focuses on diagnosis/classification without an integrated treatment or advisory engine.")
        if not has_xai:
            parts_lim.append("Lacks explainability visualization (e.g., Grad-CAM) for model decisions.")
        if not datasets_src or "Field / Primary Collected" not in datasets_src:
            parts_lim.append("Potential domain gap when transferring from curated/benchmark images to uncontrolled field lighting.")
        limitations = " ".join(parts_lim[:3])

    # Synthesize gap
    gaps = []
    if not has_rec:
        gaps.append("Does not connect disease prediction to actionable, severity-aware treatment/fungicide recommendations.")
    if not has_sev:
        gaps.append("Misses quantitative lesion severity grading (mild/moderate/severe) needed for dosage decisions.")
    if not has_xai:
        gaps.append("Limited interpretability for agronomist/farmer trust (no Grad-CAM/SHAP overlay verification).")
    if not has_mobile:
        gaps.append("Offline/edge inference latency, model size, and smartphone usability remain unvalidated.")
    if is_review:
        gaps.append("As a secondary survey, it lacks a unified open-source benchmark evaluating both detection and recommendation end-to-end.")
    gap_str = " ".join(gaps[:2]) if gaps else "End-to-end validation across diverse regions, banana cultivars, and seasonal field conditions remains open."

    # Positives
    positives = []
    if metrics_str:
        positives.append(f"Reports quantitative evaluation ({metrics_str}).")
    if models:
        positives.append(f"Explores {', '.join(models[:4])}.")
    if has_rec:
        positives.append("Addresses farmer-facing disease management/treatment guidance.")
    if has_mobile:
        positives.append("Includes mobile/web/edge deployment perspective.")
    if has_xai:
        positives.append("Incorporates explainable AI (XAI) for visual interpretability.")
    if has_sev:
        positives.append("Considers severity estimation or lesion segmentation.")
    if is_review:
        positives.append("Synthesizes broader literature trends useful for framing your survey taxonomy.")
    if not positives:
        positives.append("Relevant contribution to banana leaf disease analysis within open-access literature.")
    positives_str = " ".join(positives[:4])

    # What I think is good / How to use in your paper
    rec_notes = []
    if category == "Detection + Recommendation / Mobile Advisory":
        rec_notes.append("High direct match to your topic — cite as primary baseline for system architecture and advisory workflow.")
    elif is_review:
        rec_notes.append("Strong anchor for Section 1/2 (background, taxonomy, and comparing prior surveys against yours).")
    elif has_xai:
        rec_notes.append("Good reference for adding Grad-CAM/explainability to strengthen trust in your own proposed model.")
    elif any(k in models for k in ["YOLOv11", "YOLOv10", "YOLOv8", "YOLOv7"]):
        rec_notes.append("Useful benchmark for real-time lesion localization and field detection speed/accuracy trade-offs.")
    elif any(k in models for k in ["Vision Transformer (ViT)", "Swin Transformer", "Attention Mechanism"]):
        rec_notes.append("Strong modern reference for hybrid CNN-Transformer or attention-guided feature extraction.")
    else:
        rec_notes.append("Solid comparative baseline for your literature comparison table (accuracy vs. deployment readiness).")

    if rec.get("year", 0) >= 2024:
        rec_notes.append("Recent publication (2024+) — keeps your reference list up to date.")
    if rec.get("citations", 0) >= 15:
        rec_notes.append(f"Well-cited ({rec['citations']} citations) — adds credibility to your survey.")
    if uniq_counts:
        rec_notes.append(f"Check dataset section ({uniq_counts[0]}) to verify train/test split and leakage safeguards.")
    assessment = " ".join(rec_notes)

    out = dict(rec)
    out.update({
        "category": category,
        "models": models[:6],
        "diseases": diseases[:6],
        "dataset_str": dataset_str,
        "metrics_str": metrics_str,
        "has_recommendation": has_rec,
        "has_mobile": has_mobile,
        "has_xai": has_xai,
        "has_severity": has_sev,
        "is_review": is_review,
        "positives": positives_str,
        "findings": clean_ws(findings)[:500],
        "limitations": clean_ws(limitations)[:450],
        "gap": clean_ws(gap_str)[:400],
        "my_assessment": clean_ws(assessment)[:400],
    })
    return out


def main():
    records = json.loads(VERIFIED_JSON.read_text(encoding="utf-8"))
    analyzed = []
    for r in records:
        analyzed.append(analyze_one(r))
    ANALYZED_JSON.write_text(json.dumps(analyzed, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Analyzed {len(analyzed)} verified PDFs -> {ANALYZED_JSON}")

    # Summary stats
    from collections import Counter
    print("Categories:", dict(Counter(a["category"] for a in analyzed)))
    print("With recommendation mention:", sum(1 for a in analyzed if a["has_recommendation"]))
    print("With mobile/web/edge:", sum(1 for a in analyzed if a["has_mobile"]))
    print("With XAI/Grad-CAM:", sum(1 for a in analyzed if a["has_xai"]))
    print("With severity/seg:", sum(1 for a in analyzed if a["has_severity"]))
    print("Reviews/Surveys:", sum(1 for a in analyzed if a["is_review"]))
    print("Years:", dict(sorted(Counter(a["year"] for a in analyzed).items())))


if __name__ == "__main__":
    main()
