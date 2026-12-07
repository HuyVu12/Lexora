"""Statutory minimums for HR staff, computed by fixed rules (calc-rules-v1): no model, every step cites exact statute text.

The rules follow Bộ luật Lao động 45/2019/QH14 and Nghị định 145/2020/NĐ-CP as captured in the scope-v3 corpus;
no amendment-rules-v2 edge of that corpus targets a cited unit. Each quote is verbatim from its unit's text, so the
UI shows the passage a number rests on. Results are legal minimums for reference, not legal advice.
Money is whole đồng, rounded up: every rule is an "at least" amount, so rounding must not fall below it.
"""

from __future__ import annotations

from fractions import Fraction
import math

VERSION = "calc-rules-v1"
DOCUMENTS = {"45-2019-qh14": "Bộ luật Lao động 2019", "145-2020-nd-cp": "Nghị định 145/2020/NĐ-CP"}

BLLD = "45-2019-qh14/"
ND145 = "145-2020-nd-cp/"
# id -> (unit_id, quote); the quote must occur verbatim in the unit's text (tests/test_calculators.py checks it).
CITES = {
    "probation": (BLLD + "chapter-iii/section-1/article-26", "ít nhất phải bằng 85% mức lương của công việc đó"),
    "severance": (BLLD + "chapter-iii/section-3/article-46/clause-1", "từ đủ 12 tháng trở lên, mỗi năm làm việc được trợ cấp một nửa tháng tiền lương"),
    "severance_except": (BLLD + "chapter-iii/section-3/article-46/clause-1", "trừ trường hợp đủ điều kiện hưởng lương hưu theo quy định của pháp luật về bảo hiểm xã hội và trường hợp quy định tại điểm e khoản 1 Điều 36 của Bộ luật này"),
    "severance_time": (BLLD + "chapter-iii/section-3/article-46/clause-2", "trừ đi thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật về bảo hiểm thất nghiệp và thời gian làm việc đã được người sử dụng lao động chi trả trợ cấp thôi việc, trợ cấp mất việc làm"),
    "severance_salary": (BLLD + "chapter-iii/section-3/article-46/clause-3", "tiền lương bình quân của 06 tháng liền kề theo hợp đồng lao động trước khi người lao động thôi việc"),
    "job_loss_eligible": (BLLD + "chapter-iii/section-3/article-47/clause-1", "đã làm việc thường xuyên cho mình từ đủ 12 tháng trở lên mà bị mất việc làm"),
    "job_loss": (BLLD + "chapter-iii/section-3/article-47/clause-1", "cứ mỗi năm làm việc trả 01 tháng tiền lương nhưng ít nhất bằng 02 tháng tiền lương"),
    "job_loss_time": (BLLD + "chapter-iii/section-3/article-47/clause-2", "trừ đi thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật về bảo hiểm thất nghiệp và thời gian làm việc đã được người sử dụng lao động chi trả trợ cấp thôi việc, trợ cấp mất việc làm"),
    "job_loss_salary": (BLLD + "chapter-iii/section-3/article-47/clause-3", "tiền lương bình quân của 06 tháng liền kề theo hợp đồng lao động trước khi người lao động mất việc làm"),
    "service_rounding": (ND145 + "chapter-iii/section-2/article-8/clause-3/point-c", "trường hợp có tháng lẻ ít hơn hoặc bằng 06 tháng được tính bằng 1/2 năm, trên 06 tháng được tính bằng 01 năm làm việc"),
    "ot_weekday": (BLLD + "chapter-vi/article-98/clause-1/point-a", "Vào ngày thường, ít nhất bằng 150%"),
    "ot_weekly_off": (BLLD + "chapter-vi/article-98/clause-1/point-b", "Vào ngày nghỉ hằng tuần, ít nhất bằng 200%"),
    "ot_holiday": (BLLD + "chapter-vi/article-98/clause-1/point-c", "Vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương, ít nhất bằng 300% chưa kể tiền lương ngày lễ, tết, ngày nghỉ có hưởng lương đối với người lao động hưởng lương ngày"),
    "night": (BLLD + "chapter-vi/article-98/clause-2", "được trả thêm ít nhất bằng 30% tiền lương"),
    "night_ot": (BLLD + "chapter-vi/article-98/clause-3", "còn được trả thêm 20% tiền lương tính theo đơn giá tiền lương hoặc tiền lương theo công việc làm vào ban ngày"),
    "night_hours": (BLLD + "chapter-vii/section-1/article-106", "Giờ làm việc ban đêm được tính từ 22 giờ đến 06 giờ sáng ngày hôm sau."),
    "hourly_wage": (ND145 + "chapter-vi/section-2/article-55/clause-1/point-a", "chia cho tổng số giờ thực tế làm việc tương ứng trong tháng hoặc tuần hoặc ngày người lao động làm thêm giờ"),
    "night_ot_base": (ND145 + "chapter-vi/section-2/article-57/clause-1/point-b", "ít nhất bằng 150% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường đối với trường hợp người lao động có làm thêm giờ vào ban ngày của ngày đó"),
    "leave_normal": (BLLD + "chapter-vii/section-2/article-113/clause-1/point-a", "12 ngày làm việc đối với người làm công việc trong điều kiện bình thường"),
    "leave_heavy": (BLLD + "chapter-vii/section-2/article-113/clause-1/point-b", "14 ngày làm việc đối với người lao động chưa thành niên, lao động là người khuyết tật, người làm nghề, công việc nặng nhọc, độc hại, nguy hiểm"),
    "leave_very_heavy": (BLLD + "chapter-vii/section-2/article-113/clause-1/point-c", "16 ngày làm việc đối với người làm nghề, công việc đặc biệt nặng nhọc, độc hại, nguy hiểm"),
    "leave_seniority": (BLLD + "chapter-vii/section-2/article-114", "Cứ đủ 05 năm làm việc cho một người sử dụng lao động thì số ngày nghỉ hằng năm của người lao động theo quy định tại khoản 1 Điều 113 của Bộ luật này được tăng thêm tương ứng 01 ngày"),
    "leave_partial": (ND145 + "chapter-vii/article-66/clause-1", "lấy số ngày nghỉ hàng năm cộng với số ngày được nghỉ tăng thêm theo thâm niên (nếu có), chia cho 12 tháng, nhân với số tháng làm việc thực tế trong năm"),
    "leave_unused": (BLLD + "chapter-vii/section-2/article-113/clause-3", "chưa nghỉ hết số ngày nghỉ hằng năm thì được người sử dụng lao động thanh toán tiền lương cho những ngày chưa nghỉ"),
}

OT_RATE = {"weekday": Fraction(3, 2), "weekly_off": Fraction(2), "holiday": Fraction(3)}
# Daytime hourly pay that the extra 20% of night overtime is taken on (Nghị định 145, Điều 57.1.b).
NIGHT_BASE = {"weekday": Fraction(1), "weekly_off": Fraction(2), "holiday": Fraction(3)}
LEAVE_DAYS = {"normal": 12, "heavy": 14, "very_heavy": 16}


def _dong(value: Fraction) -> int:
    return math.ceil(value)


def _num(value: Fraction) -> float:
    return float(value)


def _step(key: str, cites: list[str], **values) -> dict:
    return {"key": key, "values": values, "cites": cites}


def _result(kind: str, amount, steps: list[dict], notes: list[dict], **extra) -> dict:
    used = sorted({c for item in steps + notes for c in item["cites"]})
    cites = {}
    for cid in used:
        unit_id, quote = CITES[cid]
        cites[cid] = {"unit_id": unit_id, "document": DOCUMENTS[unit_id.split("/", 1)[0]], "quote": quote}
    return {"kind": kind, "version": VERSION, "amount": amount, "steps": steps, "notes": notes, "cites": cites, **extra}


def severance(kind: str, months_worked: int, months_insured: int, months_paid: int, salary: int) -> dict:
    """Trợ cấp thôi việc (Điều 46) or mất việc làm (Điều 47): service years rounded per Nghị định 145, Điều 8.3.c."""
    if kind not in ("severance", "job_loss"):
        raise ValueError("Loại trợ cấp không hợp lệ")
    if min(months_worked, months_insured, months_paid, salary) < 0:
        raise ValueError("Số tháng và tiền lương không được âm")
    if months_insured + months_paid > months_worked:
        raise ValueError("Thời gian đóng bảo hiểm thất nghiệp và thời gian đã được trả trợ cấp không thể dài hơn tổng thời gian làm việc")
    counted = months_worked - months_insured - months_paid
    whole, rest = divmod(counted, 12)
    years = Fraction(whole) + (0 if rest == 0 else Fraction(1, 2) if rest <= 6 else 1)
    eligible = months_worked >= 12
    steps = [_step("eligibility", ["severance" if kind == "severance" else "job_loss_eligible"], months_worked=months_worked, eligible=eligible)]
    notes = [_step("severance_except", ["severance_except"])] if kind == "severance" else []
    if not eligible:
        return _result(kind, 0, steps, notes, eligible=False)
    steps += [
        _step("counted", [f"{kind}_time"], months_worked=months_worked, months_insured=months_insured, months_paid=months_paid, counted=counted),
        _step("years", ["service_rounding"], counted=counted, years=_num(years)),
    ]
    if kind == "severance":
        salary_months = years / 2
        steps.append(_step("salary_months_half", ["severance"], years=_num(years), salary_months=_num(salary_months)))
    else:
        salary_months = max(years, Fraction(2))
        steps.append(_step("salary_months_job_loss", ["job_loss"], years=_num(years), salary_months=_num(salary_months)))
    amount = _dong(salary_months * salary)
    steps.append(_step("amount", [f"{kind}_salary"], salary_months=_num(salary_months), salary=salary, amount=amount))
    return _result(kind, amount, steps, notes, eligible=True)


def overtime(hourly_wage: int, day_type: str, day_hours: float, night_hours: float) -> dict:
    """Overtime pay for one day (Điều 98; Nghị định 145, Điều 55 and 57), time-paid staff."""
    if day_type not in OT_RATE:
        raise ValueError("Loại ngày không hợp lệ")
    if hourly_wage < 0 or day_hours < 0 or night_hours < 0:
        raise ValueError("Tiền lương và số giờ không được âm")
    if day_hours + night_hours > 24:
        raise ValueError("Tổng số giờ làm thêm trong một ngày không thể quá 24 giờ")
    rate = OT_RATE[day_type]
    day_h, night_h = Fraction(str(day_hours)), Fraction(str(night_hours))
    # Night overtime on a working day after daytime overtime takes its 20% on 150% pay (Điều 57.1.b1).
    base = Fraction(3, 2) if day_type == "weekday" and day_h > 0 else NIGHT_BASE[day_type]
    night_rate = rate + Fraction(3, 10) + Fraction(1, 5) * base
    day_pay, night_pay = hourly_wage * rate * day_h, hourly_wage * night_rate * night_h
    rate_cite = f"ot_{day_type}"
    steps = []
    if day_h:
        steps.append(_step("ot_day", [rate_cite], hours=_num(day_h), hourly_wage=hourly_wage, rate=_num(rate), pay=_dong(day_pay)))
    if night_h:
        steps.append(_step("ot_night", [rate_cite, "night", "night_ot"] + (["night_ot_base"] if base == Fraction(3, 2) else []),
                           hours=_num(night_h), hourly_wage=hourly_wage, rate=_num(rate), base=_num(base), night_rate=_num(night_rate), pay=_dong(night_pay)))
    notes = [_step("hourly_wage", ["hourly_wage"]), _step("night_hours", ["night_hours"])]
    if day_type == "holiday":
        notes.append(_step("holiday_pay", ["ot_holiday"]))
    return _result("overtime", _dong(day_pay + night_pay), steps, notes)


def annual_leave(category: str, years_of_service: int, months_this_year: int) -> dict:
    """Paid annual leave days (Điều 113, 114; Nghị định 145, Điều 66.1 for less than 12 months)."""
    if category not in LEAVE_DAYS:
        raise ValueError("Loại công việc không hợp lệ")
    if years_of_service < 0 or not 1 <= months_this_year <= 12:
        raise ValueError("Số năm không được âm; số tháng làm việc trong năm từ 1 đến 12")
    base, extra = LEAVE_DAYS[category], years_of_service // 5
    total = Fraction(base + extra)
    days = total if months_this_year == 12 else total / 12 * months_this_year
    steps = [
        _step("leave_base", [f"leave_{category}"], days=base),
        _step("leave_seniority", ["leave_seniority"], years=years_of_service, extra=extra),
    ]
    if months_this_year < 12:
        steps.append(_step("leave_partial", ["leave_partial"], total=_num(total), months=months_this_year, days=round(_num(days), 2)))
    notes = [_step("leave_unused", ["leave_unused"])]
    return _result("annual_leave", round(_num(days), 2), steps, notes)


def probation(salary: int, offered: int | None = None) -> dict:
    """Minimum probation pay (Điều 26), and whether an offered amount meets it."""
    if salary < 0 or (offered is not None and offered < 0):
        raise ValueError("Tiền lương không được âm")
    minimum = _dong(Fraction(85, 100) * salary)
    steps = [_step("probation_min", ["probation"], salary=salary, minimum=minimum)]
    extra = {}
    if offered is not None:
        extra = {"meets": offered >= minimum, "shortfall": max(0, minimum - offered)}
        steps.append(_step("probation_offer", ["probation"], offered=offered, minimum=minimum, **extra))
    return _result("probation", minimum, steps, [], **extra)
