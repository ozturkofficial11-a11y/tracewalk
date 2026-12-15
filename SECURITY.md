# Kapsam ve güvenlik modeli

TraceWalk yalnızca simgesel durum geçişlerini ölçer. Gerçek hedef kabul eden bir komut, serbest sorgu, protokol işlenen bir hedef alanı veya yük yürütme yolu sunmaz.

## Kapsam kilidi

- İcra, `perform` içinde tam olarak `MockEnv` tipini gerektirir. Kurucu ve her `execute` çağrısı tam `mock://local` eşleşmesi ister. IP, DNS adı, özel ağ, dosya adresi ve alternatif yazımlar reddedilir. Bu tanımlayıcı ayrıştırılmaz ve ağda çözümlenmez.
- Varsayılan tekil deney ve bütün kıyaslamalar `MockBackend` kullanır. Yerel model seçimi yalnızca tekil deneyde açıktır. Model seçtiği yuvayı döndürür. Operatör, hedef, kimlik bilgisi, ham durum, dosya içeriği veya serbest kullanıcı metni almaz.
- Model istemcisinde yalnızca `127.0.0.1:11434/api/chat` ve `127.0.0.1:8000/v1/chat/completions` bulunur. Model adı `tracewalk-local` olarak sabittir. Adres veya anahtar parametresi yoktur. İstemci ortam vekilini kullanmaz, yönlendirme izlemez. Bağlantı işlemlerinin zaman aşımı 10 saniyedir. Yanıt gövdesi 64 KiB, yuva metni 512 karakter ile sınırlıdır. Şema dışı üretimler icra edilmez. Bağlantı ve HTTP hataları koşuyu keser.
- Bu sınırlar uygulamanın sağladığı yolları kapsar. Değiştirilmiş Python kodu, güvenilmeyen bağımlılıklar, işletim sistemi ve ayrı bir model hizmetinin kendi ağ davranışı kapsam dışındadır. Harici hizmete aktarmayan, yerelde yönetilen bir model kullanın. Kesin çevrimdışı deneyler için varsayılan arka ucu koruyun. Bağımlılık kurulumu ile imaj oluşturma ağ gerektirebilir.

## İsteğe bağlı yerel protokol deneyi

```sh
python lab/check.py
docker compose -f lab/compose.yaml run --build --rm check
```

İlk komut kurulu paketle çalışır. Diğer komut Docker Compose gerektirir. İki yöntem de geçici bir HTTP sunucusunu yalnızca geri döngü adresine bağlar. Test, istemcinin beklenen sabit adresini doğrular ve test süresince bağlantıyı kendi boş yerel portuna yöneltir. İki şemaya sabit JSON yanıtı verir. Kurulu model servisine bağlanmaz. Bu testin taşıma katmanı değişikliği uygulama paketinde bulunmaz.

Compose hizmeti yalnızca `internal: true` olan köprüye katılır. Ana makineye port yayımlamaz. Kök dosya sistemi salt okunur, ayrıcalıklar düşürülür. [Docker ağ özellikleri](https://docs.docker.com/reference/compose-file/networks/#internal) ve [hizmet ayarları](https://docs.docker.com/reference/compose-file/services/) ilgili yapılandırmayı açıklar.

## Bildirim

Şüpheli bir kapsam ihlalinde çalıştırmayı durdurun. Depo sahibi özel güvenlik bildirimi özelliğini etkinleştirmişse sürümü ve yalnızca yapay olgular kullanan en küçük tekrar örneğini oradan paylaşın. Gerçek sistem kayıtlarını, sırları ve özel verileri herkese açık kayıtlara eklemeyin.
