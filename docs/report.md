# Spektral yürüyüş, durum kilitli hedef mesafesinin gerisinde kaldı

**TraceWalk 0.1.0 · 16 Aralık 2026 · 19.200 ölçüm satırı · 325 farklı açık topoloji**

320 rastgele çizgede durum kilitli hedef mesafesi 313, spektral yürüyüş skoru (CTQW’nin klasik simülasyonu) 306 hedefe ulaştı. Spektral yöntem ortalama **0,466 ek adım** kullandı. Topoloji bazlı %95 güven aralığı 0,138 ile 0,813 arasında. Başarı farkının aralığı sıfırı içeriyor. Veriler daha yüksek bir spektral başarı oranını desteklemiyor.

## 1. Deney tasarımı

Her dünya için altı ana politika ve altı ablasyon koşulu var. Tümünde aynı açık şablonlar, aynı gizli dünya, aynı yuva dizisi ve en çok 24 makro adım kullanıldı. Her makro için üç yuva denendi veya ilk yeni olguda duruldu. Koşular arası öğrenme yoktur. UCB katsayısı 1'dir.

- **Trace Monoid budaması**, durum kilidi + değişme (commutation) budaması anlamına gelir. İki adımlı politikalarda eşdeğer pasif sıralar tek temsilciye indirilir. Tek adımlı `goal_dist_trace` aynı durum kilidinden yararlanır. Tek harfli kararda elenecek permütasyon yoktur.
- **Hedef mesafesi** sağlanmamış açık bağımlılıklarda hedeften geriye genişlik öncelikli arama yapar. Etkin ilk işlemleri uzaklık, maliyet ve adla sıralar. `goal_dist` başarısız bir işlemi hatırlamadığı için gizli koşullarda takılabilir. En ayırt edici karşılaştırma aynı kilide sahip iki politika arasındadır.
- **Örnek birimi** açık çizgenin `topology_id` özetidir. Yuva, gizli kurallar, fiyatlar, gürültü ve önseller özete girmez. Önce aynı tohum ve dünya eşleştirilir. Bir topolojinin bütün eşleştirilmiş farkları ortalanır. Sonra her topoloji bir oy alır. Aynı beş topolojiyle yapılan UCB ve Sharpe deneyleri bağımsız örnekleri çoğaltmaz.
- **Çıkarım** için 10.000 yerine koymalı bootstrap çekimi, sabit 20261216 tohumu ve iki yönlü Wilcoxon işaretli sıra testi kullanıldı. Yüzdelik aralık ortalama farka aittir. Wilcoxon işaret simetrisi altında sıraları sınar. Sıfırlar çıkarılır, bağlar orta sıra alır. Sıfırdan farklı fark yoksa p=1 raporlanır. P değerleri keşifseldir, çoklu karşılaştırma düzeltmesi yapılmadı.
- **Okuma kılavuzu** olarak Δ ilk politika eksi ikinci politikadır. Başarıda pozitif, adım, maliyet ve gürültüde negatif fark ilk politika lehinedir. “yp” yüzde puanını, “n” farklı topoloji sayısını, “GA” güven aralığını gösterir. “Hedef adımı” yalnızca başarılı koşulları kapsar. Tüm diğer ortalamalar başarısız koşuları da içerir. Duvar süresi ortama bağlı betimsel bir ölçümdür.

[Matematiksel model ve elmas özelliği](math_model.md) · [Önsel veri kökeni](priors.md) · [İcra sınırları](../SECURITY.md)

## 2. Rastgele üretilen çizgeler

320 tohumdan 320 farklı açık çizge üretildi. Ayrıca sembol adlarını yok sayan öncül ağacı testi 300 farklı yapı eşiğini geçti. Her adayda erişilebilirlik tam yuva bütçesiyle sabit noktaya kadar genişletilerek denetlendi. 176 çizgede başlangıçta açık önkoşulları sağlanan en az bir hedef üreticisi vardı. Bu durum hedefe doğrudan yaklaşan politikaları avantajlı kılabilir. Gizli korumalar ve etkin olmayan işlemler nedeniyle bu 176 çizgenin tek adımda çözüldüğü varsayılamaz.

| Politika | Topoloji | Başarı | Hedef adımı | Tüm adımlar | Maliyet | Gürültü | ms / koşu |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | 320 | 256/320 | 8,344 | 11,475 | 73,934 | 43,928 | 0,532 |
| `mv` | 320 | 248/320 | 8,476 | 11,969 | 78,072 | 46,181 | 1,733 |
| `mv_trace` | 320 | 286/320 | 9,311 | 10,872 | 68,928 | 40,081 | 1,627 |
| `ctqw_trace` | 320 | 306/320 | 3,252 | 4,159 | 25,075 | 14,894 | 0,915 |
| `goal_dist` | 320 | 243/320 | 1,712 | 7,075 | 42,319 | 28,637 | 0,384 |
| `goal_dist_trace` | 320 | 313/320 | 3,240 | 3,694 | 18,938 | 12,603 | 0,199 |

Spektral yürüyüş, durum kilitli mesafeye karşı adım sayısında **31 galibiyet, 248 eşitlik ve 41 yenilgi** aldı. Yalnız spektral yöntemin başardığı 3, yalnız mesafenin başardığı 10 topoloji vardı. Eşleştirilmiş başarı farkı −2,188 yüzde puanı [%95 GA −4,375 … 0,000], p=0,0923. Adım için W=886 ve p=0,01495. Maliyet farkı +6,138 birim [%95 GA 3,500 … 9,003]. Aynı yöntem kilitsiz hedef mesafesinden ve budamalı UCB'den daha az adım kullandı. Bütün karşılaştırmalar aşağıdadır.

| İlk politika − ikinci politika | n | Δ başarı (yp) ve %95 GA | Δ adım ve %95 GA | Δ maliyet ve %95 GA | Δ gürültü ve %95 GA | p (adım) |
|---|---:|---:|---:|---:|---:|---:|
| `ctqw_trace` − `goal_dist_trace` | 320 | -2,188 [-4,375 … 0,000] | 0,466 [0,138 … 0,812] | 6,138 [3,500 … 9,003] | 2,291 [0,569 … 4,109] | 0,01495 |
| `ctqw_trace` − `goal_dist` | 320 | 19,688 [15,312 … 24,062] | -2,916 [-3,672 … -2,181] | -17,244 [-22,812 … -12,140] | -13,744 [-19,119 … -8,675] | 8,814e-16 |
| `ctqw_trace` − `mv_trace` | 320 | 6,250 [2,812 … 9,688] | -6,713 [-7,463 … -5,975] | -43,853 [-49,263 … -38,506] | -25,188 [-28,488 … -21,928] | 7,004e-52 |
| `ctqw_trace` − `random` | 320 | 15,625 [11,562 … 20,000] | -7,316 [-8,097 … -6,531] | -48,859 [-54,610 … -43,069] | -29,034 [-32,806 … -25,281] | 8,031e-65 |
| `ctqw_trace` − `mv` | 320 | 18,125 [13,750 … 22,812] | -7,809 [-8,638 … -7,000] | -52,997 [-59,256 … -46,837] | -31,288 [-35,397 … -27,331] | 5,774e-61 |
| `goal_dist_trace` − `goal_dist` | 320 | 21,875 [17,500 … 26,562] | -3,381 [-4,147 … -2,647] | -23,381 [-29,522 … -17,819] | -16,034 [-21,403 … -10,962] | 1,694e-21 |
| `mv_trace` − `mv` | 320 | 11,875 [8,438 … 15,625] | -1,097 [-1,416 … -0,803] | -9,144 [-11,885 … -6,616] | -6,100 [-8,460 … -4,034] | 3,903e-18 |
| `mv_uniform` − `mv` | 320 | 18,438 [14,062 … 22,812] | -1,919 [-2,709 … -1,122] | -14,628 [-20,509 … -8,747] | -8,703 [-12,481 … -5,009] | 5,358e-05 |
| `mv_cost` − `mv` | 320 | -9,688 [-15,312 … -4,062] | 2,425 [1,397 … 3,453] | -7,344 [-14,144 … -0,541] | 10,478 [5,553 … 15,384] | 1,134e-06 |
| `ctqw` − `ctqw_trace` | 320 | -18,438 [-22,812 … -14,375] | 2,572 [1,928 … 3,250] | 18,712 [13,353 … 24,572] | 12,359 [7,650 … 17,378] | 1,388e-17 |
| `ctqw_half` − `ctqw_trace` | 320 | -0,938 [-3,125 … 0,938] | 0,097 [-0,134 … 0,338] | 0,941 [-1,013 … 2,959] | 0,503 [-0,691 … 1,741] | 0,2805 |
| `ctqw_double` − `ctqw_trace` | 320 | 0,625 [-0,938 … 2,500] | -0,159 [-0,406 … 0,097] | -1,200 [-3,256 … 0,881] | -0,844 [-2,041 … 0,381] | 0,1049 |
| `ctqw_cost` − `ctqw_trace` | 320 | 0,625 [-0,938 … 2,500] | -0,159 [-0,434 … 0,094] | -3,112 [-5,494 … -1,003] | -2,775 [-4,397 … -1,341] | 0,996 |

[Ham koşular](../results/random/runs.csv) · [Tüm yöntemler](../results/random/table.md) · [Eşleştirilmiş analiz](../results/random/contrasts.csv) · [Grafik](../results/random/comparison.png) · [Manifest](../results/random/manifest.json)

## 3. Elle tasarlanan beş dünya

128 tohum, her açık çizgenin gizli koşullarını ve yuvalarını çeşitlendirir. Politika başına 640 koşu, istatistiksel karşılaştırmada **5 topoloji** verir. Her senaryonun kendi satırında n=1 olduğu için bootstrap aralığı gözlenen farkın kendisine çöker. Bu satırlar yalnızca betimseldir.

### UCB

| Politika | Topoloji | Başarı | Hedef adımı | Tüm adımlar | Maliyet | Gürültü | ms / koşu |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | 5 | 522/640 | 11,818 | 14,064 | 42,656 | 9,902 | 0,652 |
| `mv` | 5 | 575/640 | 11,997 | 13,216 | 39,327 | 8,986 | 1,215 |
| `mv_trace` | 5 | 640/640 | 11,298 | 11,298 | 31,669 | 9,623 | 1,065 |
| `ctqw_trace` | 5 | 640/640 | 6,056 | 6,056 | 23,759 | 9,636 | 0,924 |
| `goal_dist` | 5 | 197/640 | 4,299 | 17,936 | 115,148 | 65,022 | 0,927 |
| `goal_dist_trace` | 5 | 640/640 | 5,639 | 5,639 | 21,303 | 8,750 | 0,287 |

| Dünya | n | Spektral + iz | Mesafe + iz | Δ adım ve %95 GA |
|---|---:|---:|---:|---:|
| `order` | 1 | 3,000 | 3,000 | 0,000 [0,000 … 0,000] |
| `fork` | 1 | 4,383 | 4,383 | 0,000 [0,000 … 0,000] |
| `join` | 1 | 5,000 | 5,000 | 0,000 [0,000 … 0,000] |
| `veil` | 1 | 9,367 | 8,875 | 0,492 [0,492 … 0,492] |
| `mesh` | 1 | 8,531 | 6,938 | 1,594 [1,594 … 1,594] |

Spektral yöntem `order`, `fork` ve `join` dünyalarında ortalama adım sayısında mesafeyle eşitlendi. `veil` ve `mesh` dünyalarında daha fazla adım kullandı. Beş topolojide ortalama fark +0,417 adım [%95 GA 0,000 … 1,055], p=0,5. Bu küçük, elle seçilmiş küme genel üstünlük çıkarmaya yetmez.

| İlk politika − ikinci politika | n | Δ başarı (yp) ve %95 GA | Δ adım ve %95 GA | Δ maliyet ve %95 GA | Δ gürültü ve %95 GA | p (adım) |
|---|---:|---:|---:|---:|---:|---:|
| `ctqw_trace` − `goal_dist_trace` | 5 | 0,000 [0,000 … 0,000] | 0,417 [0,000 … 1,055] | 2,456 [0,000 … 5,006] | 0,886 [0,000 … 2,658] | 0,5 |
| `ctqw_trace` − `goal_dist` | 5 | 69,219 [29,219 … 100,000] | -11,880 [-17,514 … -4,978] | -91,389 [-169,906 … -23,239] | -55,386 [-124,128 … -4,289] | 0,125 |
| `ctqw_trace` − `mv_trace` | 5 | 0,000 [0,000 … 0,000] | -5,242 [-7,931 … -2,583] | -7,909 [-19,998 … 7,583] | 0,013 [-10,191 … 13,969] | 0,0625 |
| `ctqw_trace` − `random` | 5 | 18,438 [3,594 … 35,938] | -8,008 [-12,245 … -3,341] | -18,897 [-35,191 … 0,964] | -0,266 [-7,433 … 9,473] | 0,0625 |
| `ctqw_trace` − `mv` | 5 | 10,156 [0,000 … 30,469] | -7,159 [-8,825 … -5,277] | -15,567 [-22,172 … -8,417] | 0,650 [-10,191 … 15,881] | 0,0625 |
| `goal_dist_trace` − `goal_dist` | 5 | 69,219 [29,219 … 100,000] | -12,297 [-18,250 … -5,072] | -93,845 [-174,725 … -23,239] | -56,272 [-126,786 … -4,289] | 0,125 |
| `mv_trace` − `mv` | 5 | 10,156 [0,000 … 30,469] | -1,917 [-4,152 … 0,000] | -7,658 [-17,217 … -0,319] | 0,637 [0,000 … 1,913] | 0,5 |
| `mv_uniform` − `mv` | 5 | 10,156 [0,000 … 30,469] | -1,048 [-2,788 … 0,677] | -1,281 [-6,052 … 2,736] | 1,087 [-2,756 … 6,666] | 0,375 |
| `mv_cost` − `mv` | 5 | 0,000 [0,000 … 0,000] | 0,883 [-1,247 … 2,800] | 0,523 [-7,589 … 7,173] | 0,877 [0,000 … 2,630] | 0,625 |
| `ctqw` − `ctqw_trace` | 5 | -69,219 [-100,000 … -29,219] | 11,880 [4,978 … 17,514] | 91,389 [23,239 … 169,906] | 55,386 [4,289 … 124,128] | 0,125 |
| `ctqw_half` − `ctqw_trace` | 5 | 0,000 [0,000 … 0,000] | -0,416 [-1,809 … 0,562] | -3,202 [-11,292 … 1,688] | -1,233 [-3,698 … 0,000] | 1 |
| `ctqw_double` − `ctqw_trace` | 5 | 0,000 [0,000 … 0,000] | -0,555 [-1,167 … 0,000] | -3,900 [-10,209 … 0,000] | 1,797 [0,000 … 5,391] | 0,5 |
| `ctqw_cost` − `ctqw_trace` | 5 | 0,000 [0,000 … 0,000] | -0,095 [-0,286 … 0,000] | -1,753 [-5,259 … 0,000] | -1,772 [-5,316 … 0,000] | 1 |

[Ham koşular](../results/ucb/runs.csv) · [Tüm yöntemler](../results/ucb/table.md) · [Eşleştirilmiş analiz](../results/ucb/contrasts.csv) · [Grafik](../results/ucb/comparison.png) · [Manifest](../results/ucb/manifest.json)

### Sharpe benzeri skor

| Politika | Topoloji | Başarı | Hedef adımı | Tüm adımlar | Maliyet | Gürültü | ms / koşu |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | 5 | 522/640 | 11,818 | 14,064 | 42,656 | 9,902 | 0,656 |
| `mv` | 5 | 509/640 | 16,381 | 17,941 | 51,378 | 4,966 | 1,644 |
| `mv_trace` | 5 | 640/640 | 14,075 | 14,075 | 39,998 | 5,377 | 1,312 |
| `ctqw_trace` | 5 | 640/640 | 6,056 | 6,056 | 23,759 | 9,636 | 0,926 |
| `goal_dist` | 5 | 197/640 | 4,299 | 17,936 | 115,148 | 65,022 | 0,930 |
| `goal_dist_trace` | 5 | 640/640 | 5,639 | 5,639 | 21,303 | 8,750 | 0,290 |

Yalnız ortalama–varyans ailesinde skor değişir. Rastgele yürüyüş, mesafe ve spektral politikalar ortak kontrol olarak yeniden yürütüldü. Zamanlama farkları sıralama kanıtı olarak kullanılmadı.

| İlk politika − ikinci politika | n | Δ başarı (yp) ve %95 GA | Δ adım ve %95 GA | Δ maliyet ve %95 GA | Δ gürültü ve %95 GA | p (adım) |
|---|---:|---:|---:|---:|---:|---:|
| `ctqw_trace` − `goal_dist_trace` | 5 | 0,000 [0,000 … 0,000] | 0,417 [0,000 … 1,055] | 2,456 [0,000 … 5,006] | 0,886 [0,000 … 2,658] | 0,5 |
| `ctqw_trace` − `goal_dist` | 5 | 69,219 [29,219 … 100,000] | -11,880 [-17,514 … -4,978] | -91,389 [-169,906 … -23,239] | -55,386 [-124,128 … -4,289] | 0,125 |
| `ctqw_trace` − `mv_trace` | 5 | 0,000 [0,000 … 0,000] | -8,019 [-12,525 … -4,056] | -16,239 [-32,209 … 0,311] | 4,259 [-3,594 … 16,369] | 0,0625 |
| `ctqw_trace` − `random` | 5 | 18,438 [3,594 … 35,938] | -8,008 [-12,245 … -3,341] | -18,897 [-35,191 … 0,964] | -0,266 [-7,433 … 9,473] | 0,0625 |
| `ctqw_trace` − `mv` | 5 | 20,469 [0,000 … 41,094] | -11,884 [-15,569 … -8,102] | -27,619 [-43,433 … -11,805] | 4,670 [-4,144 … 17,958] | 0,0625 |
| `mv_trace` − `mv` | 5 | 20,469 [0,000 … 41,094] | -3,866 [-6,860 … -1,259] | -11,380 [-20,702 … -1,631] | 0,411 [-0,873 … 1,913] | 0,125 |
| `mv_uniform` − `mv` | 5 | -15,000 [-33,438 … 0,000] | 3,180 [0,487 … 6,800] | 9,259 [1,102 … 19,519] | -1,798 [-4,227 … 0,000] | 0,125 |
| `mv_cost` − `mv` | 5 | -25,781 [-65,781 … 0,000] | 4,230 [1,934 … 7,158] | 11,391 [3,683 … 20,930] | -1,475 [-3,256 … 0,000] | 0,0625 |

[Ham koşular](../results/sharpe/runs.csv) · [Tüm yöntemler](../results/sharpe/table.md) · [Eşleştirilmiş analiz](../results/sharpe/contrasts.csv) · [Grafik](../results/sharpe/comparison.png) · [Manifest](../results/sharpe/manifest.json)

## 4. Bileşenlerin katkısı

### Budamasız ortalama–varyans politikası

| Deney | n | Önsel | Başarı | Adım | Δ başarı (yp) ve %95 GA | Δ adım ve %95 GA |
|---|---:|---|---:|---:|---:|---:|
| random | 320 | EPSS/KEV + zayıf | 248/320 | 11,969 | Referans | Referans |
| random | 320 | Beta(1,1) | 307/320 | 10,050 | 18,438 [14,062 … 22,812] | -1,919 [-2,709 … -1,122] |
| random | 320 | Maliyete bağlı | 217/320 | 14,394 | -9,688 [-15,312 … -4,062] | 2,425 [1,397 … 3,453] |
| ucb | 5 | EPSS/KEV + zayıf | 575/640 | 13,216 | Referans | Referans |
| ucb | 5 | Beta(1,1) | 640/640 | 12,167 | 10,156 [0,000 … 30,469] | -1,048 [-2,788 … 0,677] |
| ucb | 5 | Maliyete bağlı | 575/640 | 14,098 | 0,000 [0,000 … 0,000] | 0,883 [-1,247 … 2,800] |
| sharpe | 5 | EPSS/KEV + zayıf | 509/640 | 17,941 | Referans | Referans |
| sharpe | 5 | Beta(1,1) | 413/640 | 21,120 | -15,000 [-33,438 … 0,000] | 3,180 [0,487 … 6,800] |
| sharpe | 5 | Maliyete bağlı | 344/640 | 22,170 | -25,781 [-65,781 … 0,000] | 4,230 [1,934 … 7,158] |

Rastgele UCB deneyinde tekdüze önsel tarihsel ayara göre 59 ek başarı getirdi. Sharpe ile elle tasarlanan beş çizgede yön tersine döndü. Önsel seçimi davranışı değiştiriyor. Üretici tarihsel sınıfları geçiş başarısıyla ilişkilendirmediği için bu sonuç, EPSS'nin kendi uygulama alanındaki tahmin gücü hakkında kanıt sağlamaz. MITRE etiketleri yalnızca açıklayıcıdır.

### Spektral yürüyüşün budaması, zaman ölçeği ve maliyeti

Yukarıdaki `ctqw` satırı her iki budamayı kapatır. `ctqw_half` ve `ctqw_double` sırasıyla τ/2 ve 2τ kullanır. `ctqw_cost` skoru maliyet ile gürültünün toplamına böler. 320 topolojide budamanın çıkarılmasıyla başarı 306'dan 247'ye düştü. Her iki zaman değişikliğinde de ortalama adım farkının aralığı sıfırı içerdi. Maliyet ağırlığı için ortalama maliyet farkı −3,113 [%95 GA −5,494 … −1,003] oldu.

**Pahalı kapı sorunu kısmen azaldı.** `veil` dünyasında maliyet ağırlığıyla her iki yöntem de 128/128 hedefe ulaştı. Maliyet 59,172'den 50,406'ya, gürültü 30,469'dan 21,609'a geriledi. Ancak iki politikada da 128 koşunun her birinde en az bir sonuçsuz `DOOR` seçimi görüldü. Ağırlık bu seçimlerin toplamını 388'den 262'ye indirdi. Tek açık topoloji için bu sayıların başka dünyalara taşınabileceğini söyleyemeyiz.

| İlk politika − ikinci politika | n | Δ başarı (yp) ve %95 GA | Δ adım ve %95 GA | Δ maliyet ve %95 GA | Δ gürültü ve %95 GA | p (adım) |
|---|---:|---:|---:|---:|---:|---:|
| `ctqw_cost` − `ctqw_trace` | 1 | 0,000 [0,000 … 0,000] | -0,477 [-0,477 … -0,477] | -8,766 [-8,766 … -8,766] | -8,859 [-8,859 … -8,859] | 1 |

## 5. Tekrar üretim ve kapsam

```sh
./scripts/gate.sh
python -m tracewalk benchmark --out runs/ucb
python -m tracewalk benchmark --score sharpe --out runs/sharpe
python -m tracewalk benchmark --suite random --seeds 320 --out runs/random
python -m tracewalk verify --out results/ucb results/sharpe results/random
python scripts/paired.py results/random/runs.csv spectral_trace goal_dist_trace
python scripts/paired.py results/ucb/runs.csv ctqw_cost ctqw_trace --scenario veil
```

Referans ortam Darwin arm64, Python 3.13.6, NumPy 2.5.5, Pydantic 2.10.3 ve Matplotlib 3.11.2 kullandı. Isınma sonrası sırayla döndürülen stratejilerde politika kurulumu ve karar çevrimi ölçüldü. Dünya üretimi, dosya yazımı, karşılaştırma istatistikleri ve çizim ölçüm dışıdır. Manifest her veri dosyasının SHA-256 özetini içerir. `verify` bütün politika sonuçlarını süre hariç yeniden üretir ve karşılaştırma tablolarını yeniden hesaplar.

109 test ve iki küçük doğrulama deneyi geçti. Wilcoxon dağılımı için olası işaret atamalarının sayısı tam sayıyla tutulur. Böylece farklı NumPy sürümlerindeki son basamak farkları önlenir. Docker Engine üzerinde iç köprü ağıyla iki yerel JSON sözleşmesi ve simgesel senaryo çalıştırıldı. Gerçek bir dil modeli veya uzak GitHub Actions çalışması kullanılmadı.

## Sınırlar

Çalışma yalnızca sentetik çizgeleri kapsar. Gerçek sisteme aktarım yapılmadı. Doğrulanmış olgular silinmez, her eylem en fazla tek olgu üretir ve karar ufku sınırlıdır. Rastgele üreteç erişilebilir örneklere koşulludur. Gerçek dünya dağılımını temsil etme iddiası yoktur. Spektral yöntem iki adımlı, mesafe politikası tek adımlı bir seçim kullanır. Bu nedenle sonuçlar iki politika bütününü kıyaslar ve salt spektral çekirdeğin nedensel etkisini ayırmaz.

### Kapı denemelerini tekrar sayma

Aşağıdaki kontrol yalnızca sentetik `veil` dünyasında, yeni olgu üretmeyen `DOOR` seçimlerini sayar.

```python
from tracewalk.engine import simulate

for policy in ("ctqw_trace", "ctqw_cost"):
    counts = []
    for seed in range(128):
        events = []
        simulate("veil", seed, policy, events=events)
        counts.append(sum(e["operator"] == "DOOR" and not e["novel"] for e in events))
    print(policy, sum(counts), sum(count > 0 for count in counts))
```
