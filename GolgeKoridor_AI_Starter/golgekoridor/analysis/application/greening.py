"""Explanatory prototype index from existing categorical analysis percentages."""

import math


def greening_priority(tree, built, coverage, *, target=30.0):
    for value in (tree, built, coverage, target):
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError('Invalid percentage')
    if not (0 <= tree <= 100 and 0 <= built <= 100 and 0 <= coverage <= 100 and 0 < target <= 100):
        raise ValueError('Percentage outside range')
    if tree + built > 100.11:
        raise ValueError('Incompatible disjoint land classes')
    result = {'target_percent': target, 'tree_percent': tree,
              'built_percent': built, 'coverage_percent': coverage,
              'gap_percentage_points': round(max(0, target - tree), 1),
              'relative_deficit_percent': round(max(0, (target - tree) / target) * 100, 1),
              'score': None, 'level': None, 'reason': None}
    if coverage < 75:
        result['reason'] = 'Geçerli veri kapsamı %75 altında; öncelik hesaplanmadı.'
    elif built < 20:
        result['reason'] = 'Yapılaşmış alan göstergesi %20 altında; kentsel ağaçlandırma önceliği uygulanmadı. Açık habitatlar korunmalıdır.'
    elif tree >= target:
        result.update(score=0.0, level='Hedefe ulaşmış',
                      reason='Tahmini ağaç oranı seçili referans hedefe ulaşmış; yeni ağaçlandırma açığı hesaplanmadı.')
    else:
        score = round(.7 * result['relative_deficit_percent'] + .3 * built, 1)
        level = 'Düşük' if score < 25 else 'Orta' if score < 45 else 'Yüksek' if score < 65 else 'Çok yüksek'
        result.update(score=score, level=level,
                      reason=f'Tahmini ağaç oranı %{tree:.1f}, referans %{target:.0f} değerinin {result["gap_percentage_points"]:.1f} yüzde puan altında. Yapılaşmış alan göstergesi %{built:.1f}. Puan, proje prototipinin %70 açık ve %30 yapılaşma ağırlığıyla hesaplandı; dikim yapılabilirliği ölçülmedi.')
    return result
