# Matematiksel model ve değişmezler

Bu sayfa hangi sonuçların modelden çıktığını, hangilerinin sayısal olarak kontrol edildiğini ayırır. Uygulama tek işlemcide küçük, sonlu çizgeler kullanır. Spektral yürüyüş skoru, CTQW’nin klasik simülasyonuyla hesaplanır.

## 1. Durum, bilgi ve ödül

$F$ sonlu olgu evreni, $q\subseteq F$ doğrulanmış bilgidir. Bir olgu tür ve sembol çiftidir. Türler varlık, yetki ve bulgudur. Yetki olguları tarihsel olarak edinilmiş yetkileri gösterir. Süre aşımı, geri alma, gizli saat ve silme işlemi yoktur. Karşılaştırmada durum nesnelerinin eşitliği kullanılır. İndeks anahtarı, sıralı ve tekrarsız çiftlerin kanonik JSON gösteriminin SHA-256 özetidir. Özetin çakışmadığı varsayılır. Zaman, oturum ve HTML bu projeksiyona girmez.

$a$ operatörünün açık önkoşulları $P_a$, üretebileceği tek olgu $g_a$, özel koruma kümesi $G_a$ ve başarılı yuvası $z_a$ olsun. Bu son iki bilgi yalnız simülatördedir. Pasif okumalarda $G_a=\varnothing$. Etkisiz bir dalda başarılı yuva yoktur. Aynı tohum aynı kuralları verir. Açık önkoşul sağlanıyorsa varsayılan sabit yuva sırası ve $k$ bütçesi altında

$$
f_a(q)=
\begin{cases}
q\cup\{g_a\} & G_a\subseteq q,\ z_a\text{ ilk }k\text{ yuvadan biriyse},\\
q & \text{diğer durumlarda}.
\end{cases}
$$

Okuma laboratuvarı değiştirmeden bilgiyi artırabilir. Çevrenin dinamiği için bu durum yeterlidir. Öğrenen karar sürecini baştan üretmek için ayrıca politika belleği, tohum ve kalan bütçe gerekir.

Her yuva önerisi, yinelenmiş veya ret almış olsa da, $c_a>0$ maliyet ve $n_a\ge 0$ gürültü birimi taşır. İki birim eşit ağırlıklıdır. $J_t\in[1,k]$ öneri sayısı olsun. Tek makronun en yüksek giderini kesin aşan en küçük tam sayı $D=1+k\max_a(c_a+n_a)$ seçilir.

$$
R_t=|q_{t+1}|-|q_t|-J_t(c_a+n_a)/D.
$$

**Önerme.** Tekrarın getirisi negatiftir. Başarı tek yeni olgu kazandırır ve pozitif getiri üretir. Toplam ödül, aşağıdaki teleskopik eşitliği sağlar.

$$
\sum_{t<T}R_t=|q_T|-|q_0|-\frac{\sum_{t<T}J_t(c_{a_t}+n_{a_t})}{D}
\le |F|-|q_0|.
$$

Bu sonuç $q_t\subseteq q_{t+1}$ ve $0<J_t(c_a+n_a)<D$ eşitsizliklerinden gelir. Hesap, tam sayı payı oluşturup yalnızca sonuçta bölerek yapılır. Aynı olgu ve biçimsel gürültü üzerinden ödül biriktirilemez. İlgisiz ama gerçekten yeni bir olgu yine ödül getirebilir. Başarı ölçütü bu nedenle ayrı ve sabittir, hedefin $q$ içinde bulunması gerekir.

## 2. Trace Monoid budaması · Durum kilidi + değişme (commutation) budaması

$\Sigma$ operatör alfabesi, $I$ ise birbirinden farklı iki pasif okumanın oluşturduğu simetrik ve yansımasız bağımsızlık bağıntısıdır. Serbest monoidin birimi boş sözcüktür. Eşitlik aşağıdaki bağıntıyı içeren en küçük iki taraflı kongrüanstır.

$$
M(\Sigma,I)=\Sigma^*/{\equiv_I},\qquad
uabv\equiv_I ubav\quad ((a,b)\in I).
$$

[İz monoidinin tanımı](https://www.cslib.io/cslib-frontier/Cslib/Computability/Languages/Trace/Basic.html) bu bağıntıyı kısmi değişmelilikle kurar. `normal_form` her kesintisiz pasif bloğu sıralar. Blok sınırlarını mutasyonlar belirler. İzin verilen takaslar bir bloğun çoklu kümesini korur. Aynı çoklu kümeye sahip her blok komşu takaslarla aynı sıralı bloğa indirgenir. Bu alfabe için temsilci tektir.

**Elmas özelliği.** Çizge kurucusu bir pasifin çıktısını başka pasifin önkoşulu yapan çizgeyi reddeder. Simülatör pasiflerin gizli koruması olmasını reddeder. Dolayısıyla birlikte etkin iki okuma birbirinin etkinliğini değiştiremez. Sabit yuva düzeninde çıktıları $A,B$ boş veya tek elemanlı sabit kümelerdir. İki sıra da $q\cup A\cup B$ üretir. Mutasyonlar için takas yapılmaz. Bazı somut mutasyonlar tesadüfen aynı sonuca ulaşabilir. Bu durum genel bir değişmelilik kuralı vermez.

**Yerel kilit.** Bir makro bitince $f_a(q)=q$ ise sadece $(h(q),a)$ kilitlenir. Sabit ortamda bu öz döngünün çıkarılması erişilebilen durum kümesini değiştirmez. Bir yoldaki öz döngü çıkarıldığında sonraki işlemler aynı durumdan başlar. Kilit, durum değiştiğinde eşleşmez. `order` dünyasında $A$ başlangıçta etkisizdir. $B$ izni verir. $f_A(f_B(q_0))$ hedefi içerir, $f_B(f_A(q_0))$ içermez. Bu deneyde `A, B, A` geçerlidir.

**Sonluluk.** $m$ operatör, $u=|F\setminus q_0|$ olsun. İz kullanan bir politika her değişmeyen durumda en çok $m$ başarısız deneme yapabilir. Her durum artışı en az bir yeni olgu ekler. Böylece en geç $(u+1)m+u$ adımda hedef ya da tükenme görülür. Kullanıcı ufku önce bitebilir. Bu üst sınır politika optimalitesi veya her dış modelle tamlık iddiası vermez.

## 3. Karar ufku ve budamanın sayımı

Rastgele yürüyüş açık önkoşulu sağlanan operatörlerden eşit olasılıkla birini seçer. Ortalama–varyans ve spektral yürüyüş politikaları bir karar boyunca skorları dondurur. Tekli adayların yanında iki farklı harften oluşan ve $P_b\subseteq q\cup\{g_a\}$ sağlayan $ab$ öneklerini inceler. Uzunluk iki, bir değişme takasını ve tek bağımlılık kenarını gösterebilen en kısa ufuktur.

$$
J(a)=s_a,\qquad J(ab)=s_a+s_b.
$$

Burada $s_a$ operatör skorudur. En büyük $(J,s_a)$ sözlük sırasıyla seçilir. Son bağlayıcı ölçüt ilk eylemin alfabetik adıdır. Yalnız ilk harf uygulanır. Bir sonraki kararda bütün skorlar tekrar hesaplanır. Bu açık önkoşullara dayalı iki adımlı iyimser bir vekil amaçtır. İkinci adımın garantisi veya iki adımın beklenen toplam ödülü olarak yorumlanamaz. Hedefe ulaşıldığında çevrim durur.

İki yön de ilk aday olarak mevcutsa bağımsız çiftin büyük puanlı harfle başlayan yönü tutulur. Toplam aynıdır ve ikincil sıralama korunduğundan bu indirgeme kararın kazananını değiştirmez. Tekli adaylar korunur. Bu yüzden sırf alfabetik olarak önce geldiği için gereksiz bir okuma dayatılmaz. İkinci harf, değişmiş bir durumda yeniden etkinleşebileceğinden mevcut ilk-harf kilidiyle elenmez.

| Alan | Tam olarak ne ölçer? |
|---|---|
| `locks` | Sonuçsuz gözlemle öğrenilen benzersiz durum ve operatör çiftleri |
| `suppressed` | Kararlar boyunca ilk aday listesinden çıkarılan öğelerin toplamı. Bir kilit birçok defa sayılabilir. |
| `permutations` | Ters yöndeki eşdeğer iki harfli planların değerlendirilmediği durum sayısı |

Üç sayacı toplamak anlamlı değildir. İki harfli budama planlama işini azaltır. Aynı puan ve bağlayıcı altında davranış farkı durum kilidinden gelir. Testler tam sözcük sınıflarını ve karar ufkunda indirgenen kümeleri ayrı denetler.

### Geriye zincirleme ve hedef mesafesi

`goal_dist` her adımda açık çizgede hedeften geriye genişlik öncelikli arama yapar. Hedefi üreten bir operatörün uzaklığı 0, henüz sağlanmamış bir önkoşulunu üretenin uzaklığı 1'dir. Bir operatöre birden fazla yoldan ulaşılabiliyorsa en küçük uzaklık alınır. Arama bilinen olgularda durur. Kalan bağımlılık ağacında erişilmeyen üreticiler sonsuz uzaklık alır. Etkin ilk adımlar arasından (uzaklık, maliyet, ad) sırasındaki en küçük üçlü seçilir. Bu ölçü, çoklu önkoşulların hepsini yerine getirme maliyetinin alt sınırı olarak kullanılmaz.

`goal_dist` sonuçsuz denemeyi hatırlamaz. Gizli bir koruma aynı adımı ufka kadar yineletebilir. `goal_dist_trace` aynı aramadan önce diğer iz politikalarının durum kilidini uygular. Bir harfli ufukta yer değiştirecek çift bulunmadığından permütasyon sayacı sıfırdır. Bu karşılaştırma karar ufku ve skor kuralı açısından farklı iki politikayı kapsar.

## 4. Olasılık modeli ve sayısal kararlılık

$Y_t=\mathbf 1[q_{t+1}\ne q_t]$ olsun. Operatör başına sabit fakat bilinmeyen bir yenilik oranı varsayan çalışma modelinde koşullu gözlemler Bernoulli dağılımına uyar. Beta önseliyle bir başarı $\alpha$ değerini, bir başarısızlık $\beta$ değerini bir artırır. Olabilirlik $p^{\sum Y}(1-p)^{N-\sum Y}$ ile önsel yoğunluğunun çarpımı eşlenikliği doğrudan verir.

$$
s=\alpha+\beta,\quad \mu=\alpha/s,\quad
\sigma^2=\frac{(\alpha/s)(\beta/s)}{s+1},\quad
S_{\rm UCB}=\mu+c\sigma .
$$

Sıfır civarında birbirine yakın ikinci momentler çıkarılmaz. Dağılımdaki $p$ belirsizliği ile gelecek Bernoulli değişkeninin varyansı $\mu(1-\mu)$ ayrıdır. [Cantelli eşitsizliği](https://mathworld.wolfram.com/One-SidedChebyshevInequality.html) $c>0$ için $\Pr(p-\mu\ge c\sigma)\le(1+c^2)^{-1}$ verir. Varsayılan $c=1$ tek standart sapmadır. Bu bir sıralama skorudur, birden büyük olabilir. Belirli bir üst kuyruk sınırı $\delta$ istenirse $c=\sqrt{(1-\delta)/\delta}$ seçilebilir.

Bu güncelleme seçilen model altında tamdır. Sabit tohumlu bir dünyada tekrarlar bağımsız bilgi üretmez. Değişen durumlar ve uyarlamalı seçimler aynı parametreli Bernoulli varsayımını bozabilir. Budamasız koşuda her makro kendi kayıt akışında bir gözlemdir. Bu nedenle öğrenilen dağılımı fiziksel zafiyet olasılığı, kalibre edilmiş güven aralığı veya genel yakınsama kanıtı olarak kullanmıyoruz. [Önsel veri notu](priors.md) moment aktarımını açıklar.

### Gürültü ve maliyet içeren Sharpe benzeri skor

Sıfır referans getiri, $d=(c_a+n_a)/D$ ve $Y=1$ koşulunda kazanan yuvanın $1,\ldots,k$ arasında tekdüze dağıldığı çalışma modeli kullanılır. $Y=0$ ise $J=k$. Kazanç $R=Y-dJ$ için koşullu ortalamalar farkı $b=1+d(k-1)/2$ olur. Toplam varyans özdeşliği doğrudan aşağıdaki sonucu verir.

$$
\mathbb E R=\mu b-kd,\qquad
\operatorname{Var}R=\mu d^2(k^2-1)/12+\mu(1-\mu)b^2,\qquad
S_{\rm Sharpe}=\frac{\mathbb E R}{\sqrt{\operatorname{Var}R}}.
$$

Sonlu pozitif Beta şekilleri altında payda pozitiftir. Keyfî bir düzeltme terimi gerekmez. Gerçekleşen getiriler ayrıca Welford ile izlenir. $n$ yeni gözlem sayısı, $\Delta=x-\bar x_{\rm eski}$ için $\bar x\gets\bar x_{\rm eski}+\Delta/n$ ve $M_2\gets M_2+\Delta(x-\bar x)$ kullanılır. Deneysel popülasyon varyansı $M_2/n$ olur. İkinci çarpan, gerçek aritmetikte $\Delta(n-1)/n$ olduğundan artış negatif olamaz. Sonlu olmayan değerler ve geçersiz birikim reddedilir.

## 5. Spektral yürüyüş skoru (CTQW’nin klasik simülasyonu) ve ölçüm zamanı

Açık çizgenin iki parçalı gösteriminde operatör ve olgu köşeleri vardır. Bilinen olgular mevcut durumu simgeleyen tek bir köşede birleştirilir. Her operatör önkoşullarına ve olası çıktısına birer yönsüz kenarla bağlanır. Önkoşulsuz işlem mevcut duruma bağlanır. Çakışan kenarlar bir sayılır. Gizli korumalar ve yuvalar görülmez. İcra yönü ve önkoşullar mikro katmanda ayrıca korunur. Bu simetrik temsil, yönlü erişilebilirliğin yaklaşık bir topolojik göstergesidir.

$W$ simetrik komşuluk, $D_g$ derece matrisi ve $g$ hedef köşesi olsun. İzole köşede ters karekök sıfır alınır.

$$
H=D_g^{-1/2} W D_g^{-1/2}=H^\dagger,\qquad
\psi(0)=e_g,\qquad U(t)=V\operatorname{diag}(e^{-i\lambda_j t})V^\dagger.
$$

Başlangıç hedefte seçilir, böylece hedefle bağlantılı operatörlere yayılan genlik ölçülür. $V$ ortonormal özvektör matrisidir. Gerçek $\lambda_j$ için her üstel çarpanın mutlak değeri birdir. Dolayısıyla $U^\dagger U=I$ ve $\|\psi(t)\|_2=1$. Her tepe için $p_i(t)=|\psi_i(t)|^2$. Olasılıklar tüm köşelerde toplanır. Yalnız operatörlerin toplamının bir olması gerekmez.

### Sonlu ölçekli üstel zaman ortalaması

Tek bir saat anına duyarlılığı azaltmak için pozitif zaman üzerinde ortalaması $\tau$ olan üstel ölçü kullanılır. Sabit ortalamalı pozitif sürekli dağılımlar içinde maksimum entropili dağılımdır. Bu, üstel yoğunluğa göre göreli entropinin negatif olamamasından çıkar. Zaman ölçeği başlangıç enerji standart sapmasının tersidir.

$$
\Delta_g H=\sqrt{\langle H^2\rangle_g-\langle H\rangle_g^2}
=\sqrt{\sum_{i\ne g}|H_{ig}|^2},\qquad
\tau=1/\Delta_g H.
$$

Kısa zamanda hedefte kalma olasılığının ikinci derece terimi $-(\Delta_g H)^2t^2$ olur. Bu seçim o eğriliğin doğal zaman birimidir. $H$ pozitif bir katsayıyla çarpıldığında $\tau$ ters oranda değişir ve puan korunur. $\Delta_g H=0$ ise başlangıç bir özdurumdur, olasılık dağılımı sabittir. Bu tercih her çizgede en iyi süreyi verdiği iddiasını taşımaz.

$A_{ij}=V_{ij}\overline{V_{gj}}$ yazılırsa integral her özdeğer çifti için kapalı biçimdedir.

$$
\bar p_i=\int_0^\infty p_i(t)\,e^{-t/\tau}\frac{dt}{\tau}
=\sum_{j,\ell}\frac{A_{ij}\overline{A_{i\ell}}}
{1+i\tau(\lambda_j-\lambda_\ell)}.
$$

Paydadaki çekirdek doğrudan üstel integralden çıkar. Çapraz terimler girişimi korur. Çakışan özdeğerlerde payda birdir. Zaman ızgarası, özdeğer kümeleme eşiği veya örnekleme rastgeleliği gerekmez. Ortalama pozitif ağırlıklarla alındığından toplam olasılık korunur. [Sürekli zamanlı yürüyüşlerde ortalama karışım](https://arxiv.org/abs/1103.2578) spektral yaklaşımın arka planını verir. Buradaki sonlu ölçekli üstel ölçü sonsuz pencere düz ortalamasından farklıdır.

Uygulama Hermisyenliği doğrudan kontrol eder. $N$ matris boyutu, $\epsilon$ makine duyarlılığı olmak üzere sayısal teşhis sınırı $\epsilon N^2\max(1,\tau\max|\lambda|)$ seçilmiştir. Bu, işlem sayısı ve faz ölçeğine bağlı bir hata denetimidir. Her özçözücü için kanıtlanmış ileri hata sınırı değildir. Sınırı aşan sanal artık, negatif kütle veya toplam sapması hata üretir. Sınır içindeki negatif yuvarlama artığı sıfırlanır. Yalnızca sıralamada simetri bağlarını korumak için $\epsilon N^2$ çözünürlüğü kullanılır. Evrim sonrası norm zorla bire getirilmez.

## 6. Karmaşıklık ve sınama kapsamı

- Gözlem başına Beta, Welford ve hazır özetle küme üyeliği ortalama $O(1)$ maliyetlidir. Yeni durumun sıralama ve özetleme işi $O(|q|\log |q|)$ sürer.
- En çok $m^2$ iki harfli aday incelenir. Bunun üzerinde küme birleşimi ve önkoşul karşılaştırma maliyeti vardır. Adaylar akış halinde üretilir. Kısmi sıralama indirgemesi değerlendirilen adayları azaltır, asimptotik üst sınırı değiştirmez.
- Yoğun özayrışım ve spektral çarpımlar $O(N^3)$ süre ve $O(N^2)$ bellek ister. Bu tasarım küçük çizgeler içindir.
- Tam bütçeli `MockBackend` için beş senaryonun 19 etkinlik ve gizli koruma bileşimi taranır. Her bileşimde erişilebilir durumlar genişletilir, öz döngü silme ve iki harfli uç durum eşitliği kontrol edilir. Bu işlem tüm olası yeni çizgelerin kanıtı değildir.
- İki köşeli kapalı çözüm, işaretli elmas, karmaşık Hermisyen örnek, Gauss–Laguerre integrali, tekil spektrum ve büyük kaydırmalı Welford deneyi sayısal testlerdir. Değişken model çıktıları sabit bir $f_a$ vermeyebilir. Bu durumda kilit bütçe kararı olarak kalır ve erişilebilirliği koruma garantisi verilmez.


## 7. Rastgele çizgeler, duyarlılık ve çıkarım

### Üretim ve örnek birimi

`generate_world` ile olgu ve operatör sayıları sırasıyla 6–14 ve 6–16 tamsayı aralıklarından çekilir. $n$ olgu ve $m$ operatör için ilk $\max(1,n-m)$ olgu başta bilinir. Kalan her olgunun bir üreticisi vardır. Artan operatörler ek üreticilerdir. Kenarlar yalnız düşük numaralı olgudan yüksek numaralıya gider. Olgu katmanları, öncüllerinin en yüksek katmanına bir eklenerek elde edilebilir. Bir operatör en çok üç açık önkoşul alır. Pasif işlemler yalnız başlangıç olgularını inceler.

Öneri dağılımında pasiflik olasılığı 0,35, etkin olmayan yuva olasılığı 0,10, uygun bir gizli öncül varsa koruma olasılığı 0,25'tir. Maliyet 1–4 ve gürültü 0–3 arasında tekdüzedir. Bunlar deney parametreleridir. Ulaşılabilirlik koşulu dağılımı değiştirebilir. Başarılı olgu eklemeleri monoton olduğundan tam yuva bütçesiyle tüm etkin işlemleri sabit noktaya kadar genişletmek erişilebilirlik için yeterlidir. Hedef yoksa yeni örnek alınır. Bin başarısız adaydan sonra açık hata verilir. Makro adım sınırı, erişilebilirliğin ayrı bir kısıtıdır.

`topology_id` sıralanmış açık operatörlerin adı, etki sınıfı, ürettikleri olgu, girdiler, başlangıç olguları ve hedeften hesaplanan SHA-256 özetidir. Tohum, yuvanın rengi veya yokluğu, gizli koruma, maliyet, gürültü ve önsel dışarıda kalır. İsimlerin keyfî değiştirilmesine karşı genel bir izomorfizm testi değildir. Ayrı bir test, köşe adlarını kullanmadan öncül ağaçlarının yapısal imzalarıyla en az 300 farklı yapı bulunduğunu denetler.

### Tek değişkenli spektral karşılaştırmalar

`ctqw` iki budamayı da kapatır. `ctqw_half` ve `ctqw_double` aynı zaman ölçeğini sırasıyla 0,5 ve 2 ile çarpar. `ctqw_cost` olasılık skorunu $c_a+n_a$ toplamına böler. Bu toplam daima pozitiftir. Diğer koşullar aynıdır. `spectral_trace` ve `ctqw_trace` tek bir politikayı gösterir.

### Eşleştirilmiş istatistik

Her topoloji için aynı dünya ve yapılandırmadaki iki koşunun metrik farkları ortalanır. Sonra topoloji ortalamalarının ağırlıksız ortalaması alınır. [Yüzdelik bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) için sıralı topoloji listesinden yerine koyarak aynı sayıda birim 10.000 kez çekilir. NumPy üreteç tohumu 20261216'dır. Ortalama fark dağılımının doğrusal enterpolasyonlu 0,025 ve 0,975 kantilleri raporlanır.

[İki yönlü Wilcoxon işaretli sıra testi](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wilcoxon.html) sıfır farkları çıkarır ve eşit mutlak farklara orta sıra verir. Sıralar ikiyle çarpıldığında tamsayı olur. Her sıralı gözlem için eşit olasılıklı iki işaret üzerinden alt kuyruk atamaları dinamik programlamayla tam sayı olarak sayılır. Sıfırdan farklı $m$ fark için olasılığa dönüşümde toplam $2^m$ atama kullanılır. İki yönlü p, küçük sıra toplamına kadar olan kütlenin iki katının 1 ile sınırlandırılmasıdır. Tüm farklar sıfırsa $W=0$ ve $p=1$ döndürülür. Bu hesap yalnız NumPy kullanır.

Testin işaret simetrisi varsayımı ve ortalama farkın bootstrap aralığı farklı soruları ele alır. Tek topoloji için yeniden örnekleme aynı farkı döndürür. Böyle bir aralık dünyalar arası belirsizlik ölçmez. Eldeki beş sabit örneği geniş bir evrenden rastgele seçilmiş kabul etmek için kanıt yoktur. P değerleri çoklu karşılaştırma düzeltmesi içermeyen keşifsel değerlerdir.
