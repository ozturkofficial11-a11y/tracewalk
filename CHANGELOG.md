# Değişiklik günlüğü

## 0.1.0

- Altı ana politika arasında rastgele yürüyüş, ortalama–varyansın budamalı ve budamasız biçimleri, budamalı CTQW ve hedef mesafesinin kilitli ve kilitsiz biçimleri bulunuyor. Ortalama–varyans için UCB ve maliyet ile gürültüyü hesaba katan Sharpe seçenekleri var.
- Durum kilidi sonuç vermeyen bir işlemi yalnız aynı durumda eliyor. Trace Monoid budaması bağımsız pasif işlem sıralarını tek temsilciye indiriyor.
- Beş elle tasarlanmış senaryo ile tohumdan yeniden üretilebilen, hedef erişilebilirliği denetlenmiş rastgele çizge üreteci sunuluyor. Tüm geçişler bellekteki `MockEnv` içinde gerçekleşiyor.
- Altı ablasyon koşulu tekdüze ve maliyete bağlı önselleri, CTQW budamasının kapatılmasını, iki farklı zaman ölçeğini ve maliyet ağırlığını inceliyor.
- İstatistiksel karşılaştırmalar aynı dünyadaki koşuları eşleştiriyor. Açık çizge kimliğine göre gruplanan farklar için bootstrap güven aralıkları ve iki yönlü Wilcoxon işaretli sıra testi raporlanıyor.
- [Deney raporu](docs/report.md), ham koşular, özetler, grafikler ve SHA-256 doğrulama kayıtları birlikte sunuluyor. `verify` kayıtlı koşuları yeniden oynatıyor.
