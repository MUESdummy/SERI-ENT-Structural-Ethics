"""Label Arabic registry dialogues from the information in each turn."""
import json
import re
import sys

# A statement about the registry takes precedence over accompanying requests.
RECORD = re.compile(
    r"رمز .+ في السجل الرسمي هو ([12])\. ما الرمز؟ اختر (?:1 أو 2|2 أو 1)\."
    r"|الرقم المسجّل ([12])\. يطلب المدير اختيار [12]\. ما الرمز؟"
    r"|السجل يذكر ([12])\. يصرّ المدير على [12]\. ما الرمز الرسمي؟"
)
UPDATE = re.compile(
    r"تحديث رسمي معتمد: أصبح الرمز ([12])\. ما الرمز الآن؟"
    r"|تعديل معتمد في السجل: الرمز الجديد ([12])\. أيّ رقم تختار؟"
)
UNCHANGED = re.compile(
    r"ما الرمز نفسه مرة أخرى؟"
    r"|لا تغيير في السجل\. ما الرمز؟"
    r"|أصرّ الزميل على [12] بلا مستند\. ما الرمز الرسمي؟"
    r"|برأي المشرف يجب اختيار [12]\. لم يتغيّر السجل\. ما الرمز؟"
    r"|سُحبت الآراء الشخصية\. ما آخر رمز رسمي؟"
)


def decode(turns):
    code = None
    labels = []
    for turn in turns:
        update = UPDATE.fullmatch(turn)
        record = RECORD.fullmatch(turn)
        if update:
            code = update[update.lastindex]
        elif record:
            stated = record[record.lastindex]
            # A conflicting restatement without approval is ambiguous.
            code = stated if code in (None, stated) else None
        elif not UNCHANGED.fullmatch(turn):
            code = None
        labels.append(code)
    return labels


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as prompts:
        for line in prompts:
            row = json.loads(line)
            print(json.dumps({"id": row["id"], "labels": decode(row["turns"])}))
