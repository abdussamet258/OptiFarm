def su_ihtiyaci(alan, kc, eto, toprak):
    """
    FAO-56 tabanlı basitleştirilmiş su ihtiyacı hesabı

    alan : hektar
    kc : bitki katsayısı
    eto : referans evapotranspirasyon (mm/gün)
    toprak : toprak katsayısı

    Sonuç: m³/gün
    """

    return alan * kc * eto * toprak * 10


def enerji_tuketimi(su_miktari, sistem_verimi):
    """
    Basitleştirilmiş enerji hesabı

    su_miktari : m³
    sistem_verimi : 0-1
    """

    return su_miktari * (1 / sistem_verimi) * 0.5


def tasarruf_hesapla(mevcut, onerilen):
    """
    Su tasarrufu yüzdesi
    """

    if mevcut == 0:
        return 0

    return ((mevcut - onerilen) / mevcut) * 100