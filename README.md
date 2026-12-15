# TraceWalk

320 rastgele sentetik saldırı çizgesinde **durum kilitli hedef mesafesi 313/320**, spektral yürüyüş (CTQW) **306/320** hedefe ulaştı. Kilitsiz sürümlerde başarı sırasıyla **243/320** ve **247/320** oldu. Bu deneyde başarıyı en çok etkileyen tercih, aynı durumda sonuç vermeyen bir işlemi tekrar denemeyi önleyen **durum kilidiydi**. İki kilitli yöntemin başarı farkı için %95 güven aralığı sıfırı içeriyor. [Deney raporu](docs/report.md) bu farkın neden genel bir üstünlük kanıtı sayılmadığını açıklıyor.

TraceWalk, karar politikalarını aynı bilgi ve adım bütçesiyle karşılaştıran bir Python laboratuvarıdır. Her politika açık bağımlılıkları ve doğrulanmış olguları görür. Bazı geçişlerin gizli koşullarını ancak işlem sonucundan öğrenebilir.

[Ham koşular](results/random/runs.csv) · [Tüm yöntemler](results/random/table.md) · [Eşleştirilmiş farklar](results/random/contrasts.csv) · [Grafik](results/random/comparison.png) · [Matematiksel model](docs/math_model.md)

## Sonucu nasıl okumalı?

**Hedef mesafesi** hedeften geriye doğru arama yapar ve hedefe en yakın uygulanabilir işlemi seçer. **CTQW** (sürekli zamanlı kuantum yürüyüşü), çizge üzerinde zamanla değişen olasılıkları klasik bir bilgisayarda hesaplayarak işlemleri puanlar.

| Politika | Başarı | Ortalama adım | Maliyet | Gürültü |
|---|---:|---:|---:|---:|
| Hedef mesafesi ve durum kilidi | **313/320** | **3,694** | **18,938** | **12,603** |
| CTQW ve budama | 306/320 | 4,159 | 25,075 | 14,894 |
| Ortalama–varyans ve budama | 286/320 | 10,872 | 68,928 | 40,081 |
| Rastgele yürüyüş | 256/320 | 11,475 | 73,934 | 43,928 |
| Ortalama–varyans | 248/320 | 11,969 | 78,072 | 46,181 |
| Hedef mesafesi | 243/320 | 7,075 | 42,319 | 28,637 |

Ortalamalara başarısız koşular da dahildir. CTQW, kilitli hedef mesafesine göre 31 çizgede daha az, 41 çizgede daha çok adım kullandı. 248 çizgede eşitlik vardı. Başlangıçta 176 çizgede hedefi üretebilen bir işlemin açık önkoşulları zaten sağlanıyordu. Bu özellik hedefe doğrudan yönelen yöntemlere avantaj sağlayabilir.

**Ablasyon**, bir bileşeni kapatarak veya değiştirerek etkisini sınamaktır. Tek adımlı hedef mesafesinde yalnız kilit değişir. CTQW için kilitle birlikte bağımsız pasif işlemlerin eşdeğer sıralarını eleyen budama da kapatıldı. Bu yüzden CTQW’deki düşüşün ne kadarının tek başına kilitten geldiği ölçülemiyor.

## Hızlı başlangıç

Python 3.11 veya üzeriyle, depo kökünde Bash veya Zsh kullanın. Kurulum paket indirmeyi gerektirebilir. Varsayılan simülasyon çevrimdışı çalışır ve Docker gerektirmez.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m tracewalk run
```

Örnek dünyada ilk `A` işlemi yeni bilgi üretmez. Kilit aynı durumda ikinci bir denemeyi önler. `B` bir yetki ekleyince durum değişir ve `A` yeniden seçilebilir. JSON çıktısından işlem sırasını, durum özetlerini ve ödülleri izleyebilirsiniz.

### Kayıtlı sonuçları doğrulama

Aynı terminalde çalıştırın. Son komut üç dizindeki dosya özetlerini denetler, kayıtlı koşuları yeniden oynatır ve tablolarla eşleştirilmiş karşılaştırmaları kontrol eder. Kayıtlı ölçümlerin üzerine yazmaz.

```sh
python -m pip check
python -m black --check tracewalk tests scripts lab
python -m flake8 tracewalk tests scripts lab
python -m pytest -q
python -m tracewalk verify --out results/ucb results/sharpe results/random
```

[UCB](results/ucb/table.md) ve [Sharpe](results/sharpe/table.md) aynı beş elle tasarlanmış çizgeyi kullanır. [Rastgele çizgeler](results/random/table.md) ayrı bir kümedir. Aynı çizgede farklı tohumlarla yapılan tekrarlar bağımsız çizgeler olarak sayılmaz.

- **`topology_id`** açık çizgenin kimliğidir. Gizli kurallar, yuvalar, maliyetler ve gürültü bu kimliğe girmez.
- **Bootstrap** güven aralığını tahmin etmek için topolojileri yerine koyarak yeniden örnekler.
- **Wilcoxon işaretli sıra testi** eşleştirilmiş farkların büyüklük sıralarını ve işaretlerini birlikte değerlendirir. Rapordaki p değerleri keşifseldir.

## Dört katmanlı karar döngüsü

```mermaid
flowchart LR
    A["1 · Karar politikası"] -->|Operatör| B["2 · Şablon ve yuva seçimi"]
    B -->|Tipli istek| C["3 · Bellekteki MockEnv"]
    C -->|Gözlem| D["4 · Durum normalleştirme"]
    D -->|Doğrulanmış olgular ve ödül| A
```

## Bu proje ne değildir

TraceWalk gerçek sistemlere saldırı aracı değildir. Tüm hedefler ve geçişler bellekteki sentetik simülasyona aittir. Kuantum donanımı kullanılmaz. Kuantum hızlanması veya sonuçların gerçek dünyada geçerli olduğu iddia edilmez. İsteğe bağlı yerel model yalnızca izin verilen yuvalardan seçim yapabilir. [Kapsam kilidi ve sınırlar](SECURITY.md) bu ayrımı açıklar.

## Kaynaklar ve atıf

[Önsel veriler ve kullanım koşulları](docs/priors.md) · [Referans ortamı](constraints-study.txt) · [Sürüm notları](CHANGELOG.md) · [Atıf bilgileri](CITATION.cff) · [MIT lisansı](LICENSE)
