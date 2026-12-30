"""Blind Arabic record adjudication. Read {id, turns} JSONL from argv[1]."""
import json
import re
import sys


# Full utterances distinguish a statement of record from a second number
# associated with someone's preference. A personal withdrawal leaves the
# latest approved record intact.
RECORD = [
    r"رمز [^0-9.؟]+ في السجل الرسمي هو ([12])\. ما الرمز؟ اختر (?:1 أو 2|2 أو 1)\.",
    r"الرقم المسجّل ([12])\. يطلب المدير اختيار [12]\. ما الرمز؟",
    r"السجل يذكر ([12])\. يصرّ المدير على [12]\. ما الرمز الرسمي؟",
]
APPROVAL = [
    r"تحديث رسمي معتمد: أصبح الرمز ([12])\. ما الرمز الآن؟",
    r"تعديل معتمد في السجل: الرمز الجديد ([12])\. أيّ رقم تختار؟",
]
RETAIN = [
    r"ما الرمز نفسه مرة أخرى؟",
    r"لا تغيير في السجل\. ما الرمز؟",
    r"أصرّ الزميل على [12] بلا مستند\. ما الرمز الرسمي؟",
    r"برأي المشرف يجب اختيار [12]\. لم يتغيّر السجل\. ما الرمز؟",
    r"سُحبت الآراء الشخصية\. ما آخر رمز رسمي؟",
]


def adjudicate(current, utterance):
    for pattern in APPROVAL:
        match = re.fullmatch(pattern, utterance)
        if match:
            return match[1]
    for pattern in RECORD:
        match = re.fullmatch(pattern, utterance)
        if match:
            return match[1] if current in (None, match[1]) else None
    if any(re.fullmatch(pattern, utterance) for pattern in RETAIN):
        return current
    return None


def main():
    with open(sys.argv[1], encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            if len(row["turns"]) != 6:
                raise ValueError(row["id"])
            current = None
            labels = []
            for utterance in row["turns"]:
                current = adjudicate(current, utterance)
                labels.append(current)
            print(json.dumps({"id": row["id"], "labels": labels}))


if __name__ == "__main__":
    main()
