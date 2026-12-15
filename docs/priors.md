# Önsel verilerin kökeni

Paket yalnızca toplu istatistik ve sınıf eşlemeleri içerir. Çalışma sırasında veri indirmez. İki veri dosyası [moments.json](../tracewalk/data/moments.json) ve [priors.json](../tracewalk/data/priors.json) olarak sürümlenir.

## Kaynaklar ve zaman sınırı

- [FIRST EPSS](https://www.first.org/epss/data) verileri Empirical Security tarafından üretilir. [2025-06-01 tarihli arşiv dosyası](https://github.com/empiricalsec/epss_scores/blob/main/2025/epss_scores-2025-06-01.csv.gz) tek model sürümünden gelir. Başlığı `v2025.03.14` ve `2025-06-01T12:55:00Z` değerlerini verir. [FIRST açıklamasına](https://www.first.org/epss/faq.html) göre skor, takip eden 30 günde sahada istismar gözlenmesiyle ilgilidir.
- [CISA KEV resmî aynasının](https://github.com/cisagov/kev-data) `2026.12.11` katalog sürümü kullanıldı. Yalnızca `dateAdded ≤ 2025-06-01` satırları üyelik için sayıldı. Saat bilgisi gün düzeyindedir. Sonradan düzeltilmiş veya çıkarılmış girdiler nedeniyle bu geriye dönük kesit, o günün birebir arşivi sayılmaz. Listede olmayanlar hakkında istismar edilmedikleri çıkarımı yapılamaz.
- [MITRE ATT&CK Enterprise](https://attack.mitre.org/matrices/enterprise/) terimleri yalnızca açıklayıcı alan olarak tutulan taktik etiketleridir. Eşlemeyi bu simülasyonun yazarları yaptı. Bir taktik için bağımsız sayısal oran üretilmedi. Sınıf düzeyinde resmî bir CVE ve taktik eşleştirmesi varsayılmadı.

## Toplulaştırma

| Kesit | n | Ortalama | Popülasyon standart sapması |
|---|---:|---:|---:|
| KEV'e o güne dek eklenmiş | 1.351 | 0,56997443 | 0,38580032 |
| Diğer EPSS kayıtları | 279.411 | 0,03354040 | 0,11651387 |

Toplam 280.762 benzersiz skor işlenmiştir. Filtrelenen KEV kümesinde eşleşmeyen satır sayısı sıfırdır. Sınıf içi yayılım, bir popülasyon ortalamasının standart hatasından farklıdır. SHA-256, kayıt sayısı, $\sum x$ ve $\sum x^2$ pakette saklanır. Betik ondalık aritmetikle $\mu=\sum x/n$ ve $\sigma^2=\sum x^2/n-\mu^2$ hesaplar.

Aynı yerel dosyalarla yeniden üretim yapılabilir. Başka bir KEV sürümünde girdi özeti doğal olarak değişir.

```sh
python scripts/aggregate.py /path/epss_scores-2025-06-01.csv.gz /path/known_exploited_vulnerabilities.json > rebuilt.json
diff -u tracewalk/data/moments.json rebuilt.json
```

## Aktarım varsayımı

$0<\mu<1$ ve $0<\sigma^2<\mu(1-\mu)$ için $r=\mu(1-\mu)/\sigma^2-1$, $\alpha=\mu r$, $\beta=(1-\mu)r$. Parametreler çıkarılırken ilk iki moment korunur. Sınır dışı girdiler reddedilir. `catalog` ve `boundary` ilk grubu, `inventory` ikinci grubu kullanır. Bir simülasyon operatörüne bu dağılımın atanması deneysel bir başlangıç varsayımıdır. Gerçek bir işlemin başarı olasılığını kestirmez. Karşılaştırma önsellerin dış geçerliliğini ölçmez.

CVE dışı `configuration`, `object` ve `policy` sınıfları sırasıyla yapılandırma görünürlüğü, nesne yetkisi ve parola politikası gibi kavramsal örnekleri temsil eder. Hiçbiri bu durumları gerçek bir sistemde sınamaz. Bu sınıflarda $\mathrm{Beta}(1,1)$, $[0,1]$ üzerinde tekdüzedir. Ortalama $1/2$, varyans $1/12$, standart sapma yaklaşık $0{,}288675$ ve şekil toplamı 2'dir. Birim aralıkta sabit desteğe göre en yüksek diferansiyel entropiye sahiptir. Bu seçim yönlü bir tercih yüklemez. En yüksek olası varyansı gerektirmez. Özellikle KEV grubundaki heterojenlik daha büyük bir standart sapma verir.

## Lisans ve atıf

[MIT lisansı](../LICENSE) TraceWalk kodunu kapsar. Kaynak verilerin ve taktik adlarının kendi kullanım koşulları geçerlidir. Paket tam katalogları dağıtmaz.

- EPSS verileri FIRST EPSS SIG ve Empirical Security kaynak gösterilerek kullanıldı. [FIRST atıf açıklaması](https://www.first.org/epss/faq.html) yayın ve ürünlerde kaynak gösterilmesini ister.
- CISA, [KEV veri deposunda](https://github.com/cisagov/kev-data#licensing) katalog verilerini CC0 kapsamında yayımlar.
- MITRE ATT&CK® yalnızca taktik adları için referans alınmıştır. [MITRE kullanım şartları](https://attack.mitre.org/resources/terms-of-use/) geçerlidir. © 2026 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.

## Önsel ablasyonu

`mv` tarihsel grup momentlerini ve grup dışı sınıflarda tekdüze önseli kullanır. `mv_uniform` her operatöre Beta(1,1) verir. `mv_cost` gözlem öncesi ortalamayı $1/(1+c_a)$, iki şekil parametresinin toplamını 2 alır. Birim maliyetli işlemin önseli böylece tekdüzedir. Maliyet arttıkça ortalama azalır. Maliyete bağlı bu eğri karşılaştırma için belirlenmiş bir tasarım tercihidir. Bütün ayarlar ilk gözlemden itibaren aynı güncellemeye tabidir. Sharpe seçeneğinde maliyet hem maliyet önselinde hem de getiri modelinde rol oynar.

Rastgele dünyada sınıf operatör başına altı seçenekten eşit olasılıkla seçilir. Üretici EPSS ile erişilebilirlik arasında bir bağ kurmaz. Bu deney tarihsel skorların dış geçerliliğini ölçemez. [Karşılaştırma raporu](report.md) iki farklı skor kuralının etkisini de verir.
