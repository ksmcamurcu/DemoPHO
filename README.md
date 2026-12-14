# Wox

Wox, kendi sanal makine motorunu geliştiren bir masaüstü prototipidir. Windows `.exe` ve Linux `.AppImage` olarak paketlenir. Arayüz Tkinter ile uygulamanın içindedir; kullanıcıdan ayrıca C++ çalışma zamanı indirmesi istenmez.

## Şu anki durum

Wox Core 0.1.0-prototype, kendi tanımlı `Wox Bytecode v1` komut kümesini ve sınırlandırılmış bir x86 16-bit gerçek kip CPU adımını içerir. x86 önyükleme sektörü 1 MiB sanal bellekte en fazla 100.000 komut çalıştırabilir; BIOS 10h metin çıktısı desteklenir. Bytecode denemesi dört kayıtçı ve 64 KiB sanal bellek sunar. Motor konak dosyalarına, ağa veya işletim sistemine erişemez.

**Henüz Ubuntu, Parrot, Pardus ARM veya Windows ISO’larını başlatamaz.** Mevcut x86 denemesi disk BIOS kesmelerini (`INT 13h`), 32/64-bit kipleri, ARM64'ü, sanal aygıtları veya disk denetleyicilerini desteklemez. Bu sistemler için bu bileşenler geliştirilmelidir. Kendi motoruyla güvenilir işletim sistemi sanallaştırması uzun soluklu bir mühendislik çalışmasıdır; Wox şu anda ana bilgisayar için güvenlik garantisi vermez. Güvenilmeyen ISO’ları çalıştırmak için kullanmayın.

### Demo Keon

Wox'taki **Demo Keon** sekmesi, ileride konuk ekrana bağlanacak masaüstünün görsel önizlemesidir; henüz Linux çekirdeği veya ISO çalıştırmaz. Özgün, basit çöp adam karakterleri kendi aralarında konuşur; **Çöp adam ekle** ile yeni karakter eklenebilir. DemoPHO sohbeti bu prototipte çevrimdışı ve kural tabanlıdır; harici AI servisine bağlanmaz ve mikrofon/ses kullanmaz. Gerçek Demo Keon Linux konuğu, Wox'un kendi motoruna 32/64-bit işlemci, bellek, disk ve aygıt desteği eklendikten sonra önyüklenebilir.

## Geliştirme

Python 3.11 veya üzeri gerekir. Sanal ortam oluşturup test bağımlılıklarını yükleyin:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
```

Linux:

```bash
source .venv/bin/activate
python -m pip install -e ".[test]"
```

Wox penceresini başlatın:

```bash
python -m app.main
```

Testleri çalıştırın:

```bash
python -m pytest
```

## Yerel API

Wox açıldığında API varsayılan olarak yalnızca bu bilgisayarda `127.0.0.1:8000` adresinde başlar. Belgeler `/docs`, OpenAPI 3.1 şeması `/openapi.json` adresindedir. Aynı yerel ağdaki cihazlardan erişmek için `WOX_API_HOST=0.0.0.0` ve güçlü bir `WOX_API_TOKEN` belirleyin; ağdan gelen `/health` dışındaki isteklerde `Authorization: Bearer <token>` başlığı gerekir. Token olmadan ağ arayüzüne bağlanma reddedilir. Windows PowerShell'de `$env:WOX_API_HOST="0.0.0.0"; $env:WOX_API_TOKEN="uzun-rastgele-token"`; Linux'ta `WOX_API_HOST=0.0.0.0 WOX_API_TOKEN="uzun-rastgele-token" python -m app.main` kullanabilirsiniz. İstemciler ana bilgisayarın yerel IP adresini ve `WOX_API_PORT` değerini kullanmalıdır. Ağ erişimini yalnızca güvendiğiniz özel ağlarda etkinleştirin; herkese açık internete açmayın.

- `GET /health`
- `GET /api/v1/engine` — motor yetenekleri ve sınırları
- `POST /api/v1/engine/run` — sınırlı Wox Bytecode programı çalıştırma
- `POST /api/v1/engine/boot-sector` — imzası doğrulanan 512 baytlık x86 16-bit boot sektörünü sınırlı komut kümesinde çalıştırma
- `POST /api/v1/engine/kvm-smoke` — Linux KVM üzerinde sabit CPU/COM1 testi
- `POST /api/v1/chat` — yapılandırılmış OpenAI-compatible AI sağlayıcısıyla DemoPHO sohbeti

Motorun adım sayısı, program uzunluğu, kayıtçı sayısı ve belleği sabit sınırlarla korunur. Programlar Python kodu veya konak komutları çalıştıramaz. Masaüstü arayüzündeki **x86 önyükleme denemesi** sekmesi örnek boot sektörünü çalıştırır; bu, gerçek işletim sistemi boot desteği değildir.

Gerçek AI sohbeti için `WOX_AI_BASE_URL` (HTTPS ve `/v1` dahil), `WOX_AI_API_KEY` ve `WOX_AI_MODEL` değerlerini API sunucusunda yapılandırın. Örnek: `https://api.openai.com/v1`. Bu değerler mobil uygulamaya gömülmez. Anahtar yoksa API açıkça `503` döndürür; yapay/önceden hazırlanmış AI yanıtı üretmez. Mobil istemcide sunucunun HTTPS adresi ve gerekiyorsa `WOX_API_TOKEN` girilir. Yerel API’yi mobil ağdan güvenle sunmak için TLS reverse proxy kullanın. API, modelden gelen metin/kod taslaklarını çalıştırmaz veya cihazlara kurmaz; sağlayıcı kullanımı ücret doğurabilir.

Linux'ta Wox, QEMU'yu çağırmadan `/dev/kvm` ile doğrudan bir vCPU ve sınırlı konuk belleği oluşturabilir. Motor x86-64 vCPU smoke testini, 256 KiB SeaBIOS firmware denemesini, E820 belleği, i440FX PCI kimliği, BIOS flash gölge alanı ve salt-okunur ISO9660/ATAPI CD-ROM aygıtını içerir. Depodaki 39 MiB'lık test ISO'su SeaBIOS'dan ATAPI aygıtına ulaşır. Gerçek Linux oturumu, masaüstü/girdi ve kalan aygıt desteği henüz tamamlanmadığından bu sürüm çalışan bir Linux konuk sistemi olarak sunulmaz. **KVM vCPU testi** sadece sınırlandırılmış x86-64 ve firmware/ATAPI ilerlemesini doğrular. Windows için henüz bir donanım sanallaştırma arka ucu yoktur.

## Paketleme

Windows ve Linux paketleri GitHub Actions’taki **Wox paketlerini oluştur** iş akışıyla derlenir. `v*` etiketi yayımlandığında iş akışı testleri ve platform paketlemelerini tamamlar, ardından `Wox.exe`, `Wox-x86_64.AppImage` ve `Wox-Linux-x86_64.tar.gz` dosyalarını GitHub Release varlıkları olarak ekler. AppImage statik FUSE3 runtime kullanır ve `libfuse2` istemez; Linux sisteminde `/dev/fuse` aygıtı bulunmalıdır. İndirme çalıştırma iznini korumazsa tar arşivini dosya yöneticisiyle çıkarın; içindeki AppImage'ı çalıştırın veya FUSE gerektirmeyen `Wox` uygulamasını açın. Depoda **Actions → Wox paketlerini oluştur → Run workflow** ile elle çalıştırma yalnızca Actions artifacts üretir; Release oluşturmaz. Paketler özel Wox motor prototipini ve arayüzü içerir; QEMU/VirtualBox içermez.

ISO indirmeleri uygulamanın **ISO arşivi** sekmesinden kullanıcı isteğiyle başlatılır. Ubuntu LTS ve Parrot indirmeleri resmî metadata üzerinden sürümü ve SHA özetini denetler; yeni dosya doğrulandıktan sonra eski sürüm silinir. Pardus ARM64 için resmî sanal makine ISO’su bulunmadığından kullanıcı kendi ARM64 imajını seçebilir. Lisanslı Windows ISO’su kullanıcı tarafından seçilir; Windows ISO’su uygulamayla dağıtılmaz. İndirilen ISO’lar kullanıcı veri klasöründe saklanır.

ISO’lar şu an yalnızca indirilebilir ve saklanabilir; Wox Core bu prototipte henüz işletim sistemi ISO’su başlatamaz.

## Mobil kullanıcı onaylı Keon prototipi

Android APK ve iOS IPA kaynakları depoda bulunur:

- `mobile/android/` — native Android uygulaması
- `mobile/ios/` — SwiftUI iOS uygulaması

Mobil uygulama adı `KeonXAI`, Android `applicationId` ve iOS bundle ID `com.keon.ai.x.dark` olarak ayarlanmıştır.

Her yeni cihazda “Bana yardım et” ve “Hayır” seçenekli açık kullanıcı onayı gösterilir. Uygulama kendini otomatik kopyalayamaz, yükleyemez veya yayamaz; maddi işlemler ve teşhis yapamaz. Mesaj, telefon, Bluetooth, Wi-Fi, NFC, depolama, kamera, mikrofon ve ekran yetkileri yalnızca ilgili işletim sisteminin izin akışıyla alınabilir.

Android debug APK’sı:

```bash
cd mobile/android
./gradlew assembleDebug
```

Çıktı: `mobile/android/app/build/outputs/apk/debug/app-debug.apk`

IPA: Linux ortamında imzasız IPA üretilemez. iOS kaynağı macOS’taki Xcode ile imzalanmalı; Apple Developer hesabı, Distribution sertifikası ve provisioning profile gerektirir. Kaynaklar paketlere çevrilmeden önce Apple ve App Store izinlerini ayrıca kontrol etmelidir.

Sürüm akışı iOS kaynağını macOS/Xcode üzerinde derler ve imzasız `KeonXAI-DemoPHO-unsigned.ipa` olarak release’a ekler. Gerçek iPhone kurulumunda veya App Store dağıtımında Apple Developer imzası ve profili gereklidir.
