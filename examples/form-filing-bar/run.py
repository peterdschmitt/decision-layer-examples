from filing import blanks_vs_values, by_field, file_form, score, set_bar
from made_up_forms import decide, fill_in, make_forms, rows

calibration = rows(make_forms(300, seed=1))
test = rows(make_forms(500, seed=2))

for target in (0.95, 0.98):
    bar = set_bar([(p, ok) for _, _, p, ok in calibration], target)
    filed, right = score([(p, ok) for _, _, p, ok in test], bar)
    print(f"target {target:.0%}: bar {bar:.3f}, unseen forms: {filed:.1%} filed, {right:.1%} of filed right")

bar = set_bar([(p, ok) for _, _, p, ok in calibration], 0.95)
print("\nField by field on unseen forms:")
for field, (filed, right) in by_field(test, bar).items():
    print(f"  {field:20s} {filed:6.1%} filed, {right:6.1%} right")
print("\nBlanks and values on unseen forms:")
for kind, (filed, right) in blanks_vs_values(test, bar).items():
    print(f"  {kind:6s} {filed:6.1%} filed, {right:6.1%} right")

form = make_forms(1, seed=3)[0]
filed, to_person = file_form(form, fill_in, decide, bar)
print(f"\nOne form: {len(filed)} filed, {len(to_person)} to a person: {sorted(to_person)}")
