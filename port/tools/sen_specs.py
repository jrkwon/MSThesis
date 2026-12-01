"""Specs for the SEN-*.TXT sentences that had no .RCK input."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_rck import A, D, V, Nn, render  # noqa: E402

COMMON = [
    "Created on 2026-12-01 for the ported generator (port/); not a 1993 file.",
    "Encoding conventions: see 'Inputs made from SEN-*.TXT' in port/README.md.",
]

SPECS = {
    "RESULT5.RCK": ("SEN-1-0.TXT", "이 책들은 글씨가 너무 작습니다", V(
        "작", "작습니다",
        [("EWFORM", "DECLM"), ("OHONOR", "HIGHR3"), ("TENSE", "PRESNT"),
         ("ADJNAT", "+")],
        [("TOPIC", Nn("책", "책들은", [("PRENEW", D("이"))], plural=True)),
         ("SUBJ", Nn("글씨", "글씨가")),
         ("ADVEW", A("너무"))])),

    "RESULT6.RCK": ("SEN-1-1.TXT", "저 사람들은 웃옷이 소매가 짧군요", V(
        "짧", "짧군요",
        [("EWFORM", "EXCLM"), ("OHONOR", "HIGHR2"), ("TENSE", "PRESNT"),
         ("ADJNAT", "+")],
        [("TOPIC", Nn("사람", "사람들은", [("PRENEW", D("저"))], plural=True)),
         ("SUBJ2", Nn("웃옷", "웃옷이")),
         ("SUBJ", Nn("소매", "소매가"))])),

    "RESULT7.RCK": ("SEN-1-2.TXT", "저기 서 있는 사람들은 웃옷의 소매가 짧군요", V(
        "짧", "짧군요",
        [("EWFORM", "EXCLM"), ("OHONOR", "HIGHR2"), ("TENSE", "PRESNT"),
         ("ADJNAT", "+")],
        [("TOPIC", Nn("사람", "사람들은", [
            ("PREN", V("서", "서_있는",
                       [("EWFORM", "PRENPR"), ("TENSE", "PRESNT"),
                        ("STATE", "+")],
                       [("ADVEW", A("저기"))]))], plural=True)),
         ("SUBJ", Nn("소매", "소매가", [("PREN", Nn("웃옷", "웃옷의"))]))])),

    "RESULT8.RCK": ("SEN-2-1.TXT", "그 분이 노벨상을 타게 되었다는 소문이 있다", V(
        "있", "있다",
        [("EWFORM", "DECLM"), ("OHONOR", "LOWER1"), ("TENSE", "PRESNT"),
         ("ADJNAT", "+")],
        [("SUBJ", Nn("소문", "소문이", [
            ("PREN", V("타", "타게_되었다는",
                       [("EWFORM", "PRENPR"), ("TENSE", "PAST"),
                        ("BECOME", "+")],
                       [("SUBJ", Nn("분", "분이", [("PRENEW", D("그"))])),
                        ("OBJ", Nn("노벨상", "노벨상을"))]))]))])),

    "RESULT9.RCK": ("SEN-2-2.TXT", "앞발이 짧은 토끼가 뜀박질을 잘 하는 이유를 알겠지?", V(
        "알", "알겠지",
        [("EWFORM", "IRROM"), ("OHONOR", "LOWER2"), ("TENSE", "FUTURE")],
        [("OBJ", Nn("이유", "이유를", [
            ("PREN", V("하", "하는",
                       [("EWFORM", "PRENPR"), ("TENSE", "PRESNT")],
                       [("SUBJ", Nn("토끼", "토끼가", [
                           ("PREN", V("짧", "짧은",
                                      [("EWFORM", "PRENPA"),
                                       ("TENSE", "PRESNT"), ("ADJNAT", "+")],
                                      [("SUBJ", Nn("앞발", "앞발이"))]))])),
                        ("OBJ", Nn("뜀박질", "뜀박질을")),
                        ("ADVEW", A("잘"))]))]))])),

    "RESULT11.RCK": ("SEN-4.TXT", "어떤 청년이 \"이 근처에 혹시 절이 있습니까?\"라고 물었다", V(
        "묻", "물었다",
        [("EWFORM", "DECLM"), ("OHONOR", "LOWER1"), ("TENSE", "PAST"),
         ("IRRGLA", "DIRGL")],
        [("SUBJ", Nn("청년", "청년이", [("PRENEW", D("어떤"))])),
         ("QUADIR", V("있", "있습니까라고",
                      [("EWFORM", "IRROM"), ("OHONOR", "HIGHR3"),
                       ("TENSE", "PRESNT"), ("ADJNAT", "+")],
                      [("SPLOC", Nn("근처", "근처에", [("PRENEW", D("이"))])),
                       ("ADVEW", A("혹시")),
                       ("SUBJ", Nn("절", "절이"))]))])),

    "RESULT12.RCK": ("SEN-5.TXT", "봄이 되면, 꽃이 피고 새가 운다", V(
        "울", "운다",
        [("EWFORM", "DECLM"), ("OHONOR", "LOWER1"), ("TENSE", "PRESNT"),
         ("IRRGLA", "RFALL")],
        [("ADVEW", V("피", "피고",
                     [("EWFORM", "SMPLAR"), ("TENSE", "PRESNT")],
                     [("ADVEW", V("되", "되면",
                                  [("EWFORM", "IFEXPL"), ("TENSE", "PRESNT")],
                                  [("SUBJ", Nn("봄", "봄이"))])),
                      ("SUBJ", Nn("꽃", "꽃이"))])),
         ("SUBJ", Nn("새", "새가"))])),

    "RESULT13.RCK": ("SEN-6.TXT", "나는 아직도 그를 사랑하고 있음을 이제야 알았습니다", V(
        "알", "알았습니다",
        [("EWFORM", "DECLM"), ("OHONOR", "HIGHR3"), ("TENSE", "PAST")],
        [("OBJ", Nn("음", "음을", [
            ("PREN", V("사랑하", "사랑하고_있",
                       [("EWFORM", "GENCON"), ("TENSE", "PRESNT"),
                        ("PRGRSS", "+")],
                       [("TOPIC", Nn("나", "나는", nnform="NORMLN")),
                        ("ADVEW", A("아직도")),
                        ("OBJ", Nn("그", "그를"))]))])),
         ("ADVEW", A("이제야"))])),

    "RESULT14.RCK": ("SEN-7.TXT", "나는 그가 학생임을 몰랐어요", V(
        "모르", "몰랐어요",
        [("EWFORM", "DECLM"), ("OHONOR", "HIGHR2"), ("TENSE", "PAST"),
         ("IRRGLA", "RUEIRGL")],
        [("TOPIC", Nn("나", "나는")),
         ("OBJ", Nn("ㅁ", "ㅁ을", [
             ("PREN", V("학생", "학생이",
                        [("EWFORM", "GENCON"), ("TENSE", "PRESNT"),
                         ("COPULA", "+")],
                        [("SUBJ", Nn("그", "그가"))]))]))])),
}


def build(outdir):
    for name, (src, sentence, root) in SPECS.items():
        comment = ["", f"Made from {src} (1993 analysis notes).",
                   f"Target sentence: {sentence}"] + COMMON + [""]
        with open(os.path.join(outdir, name), "wb") as f:
            f.write(render(root, comment))


if __name__ == "__main__":
    build(sys.argv[1])
