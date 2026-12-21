"""Multilingual retrieval engine with character n-gram TF-IDF and cosine similarity."""
import json
import re
import unicodedata
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = json.loads(Path(__file__).with_name("knowledge.json").read_text(encoding="utf-8"))
PROGRAMMES = DATA["programmes"]
BY_NAME = {p["name"]: p for p in PROGRAMMES}
TRAINING = [(intent, phrase) for intent, phrases in DATA["intents"].items() for phrase in phrases]
PRIORITY = ["compare","hostel","scholarship","document","placement","deadline","contact","eligibility","duration","fee","apply","courses","campus","greet","thanks"]

def normalize(text):
    text = "".join(c.lower() if unicodedata.category(c)[0] in "LMN" else " " for c in text)
    return " ".join(text.split())

VECTORIZER = TfidfVectorizer(analyzer="char", ngram_range=(2,3), sublinear_tf=True)
MATRIX = VECTORIZER.fit_transform([normalize(p) for _,p in TRAINING])

def classify(text):
    direct = {label for label, phrase in TRAINING if f" {normalize(phrase)} " in f" {text} "}
    for label in PRIORITY:
        if label in direct:
            return label
    query = VECTORIZER.transform([text])
    scores = cosine_similarity(query, MATRIX)[0]
    k = int(scores.argmax())
    return TRAINING[k][0] if scores[k] >= 0.42 else None

def extract_courses(text):
    hits = []
    padded = f" {text} "
    for p in PROGRAMMES:
        for a in p["aliases"]:
            a = normalize(a)
            start = padded.find(f" {a} ")
            if start >= 0:
                hits.append((start, start+len(a)+1, p))
    chosen = []
    for h in sorted(hits, key=lambda x:x[1]-x[0], reverse=True):
        if not any(h[2]["name"] == s[2]["name"] or max(h[0],s[0]) < min(h[1],s[1]) for s in chosen):
            chosen.append(h)
    return [h[2] for h in sorted(chosen, key=lambda x:x[0])]

def detect_language(q, pref, previous):
    if isinstance(pref,str) and pref in {"en","hi","hinglish"}:
        return pref
    if re.search(r"[\u0900-\u097f]", q):
        return "hi"
    if re.search(r"\b(kaise|kya|hai|hain|hoga|hogi|kitn\w*|bhai|mujhe|muje|batao|btao|bta|krna|karna|chahiye|chiye|karo|kab|kaha|ka|ki|ke|aur|mein|me|nahi|nahin|mil|sakti|sakta|hlo|hii+)\b",q,re.I):
        return "hinglish"
    if normalize(q) in {"hi","hello","hey","thanks","ok","yes","no"} and isinstance(previous,str) and previous in {"en","hi","hinglish"}:
        return previous
    return "en"

def inr(n):
    s=str(n)
    if len(s)<=3: return "₹"+s
    prefix,end=s[:-3],s[-3:]
    groups=[]
    while prefix:
        groups.insert(0,prefix[-2:])
        prefix=prefix[:-2]
    return "₹"+",".join(groups+[end])

def answer(question, context=None, preference="auto"):
    context=context if isinstance(context,dict) else {}
    text=normalize(question)
    language=detect_language(question,preference,context.get("lang"))
    found=extract_courses(text)
    previous=context.get("course","")
    p=found[0] if found else BY_NAME.get(previous if isinstance(previous,str) else "")
    label=classify(text)
    if len(found)>1:
        label="compare"
    elif found and (not label or label in {"greet","thanks"}):
        pending=context.get("pending")
        label=pending if isinstance(pending,str) and pending in {"fee","duration","eligibility"} else "fee"
    if not label and text in {"yes","haan","han","ha","ok","okay","theek","हाँ"}:
        label="ack"
    label=label if label in DATA["answers"][language] else "unknown"
    name=p["name"] if p else ""
    # All public information is stored as authored, localized FAQ answers, not generated guesses.
    result=dict(DATA["answers"][language][label][name])
    result["context"]={"course":name or None,"lang":language,"pending":result["context"].get("pending")}
    if label=="compare" and len(found)>1:
        unit={"en":(" years","/year"),"hi":(" साल","/वर्ष"),"hinglish":(" saal","/year")}[language]
        result.update(text="\n".join(f'{c["name"]} · {c["level"]} · {c["years"]}{unit[0]} · {inr(c["fee"])}{unit[1]}' for c in found)+"\n\n"+{
            "en":"Published 2026–27 annual fees. Confirm programme-specific eligibility with admissions.",
            "hi":"2026–27 की प्रकाशित सालाना फीस। पात्रता की पुष्टि एडमिशन कार्यालय से करें।",
            "hinglish":"2026–27 ki yearly fees hain. Eligibility RBU admission office se confirm kar lo."}[language],
            source=DATA["sources"]["fee"],suggestions=["Admission process","Scholarships"],matched=True)
    result["intent"]=label
    return result
