import { expect, test } from "@playwright/test";

async function login(page, email, password) {
  await page.goto("/");
  await page.getByLabel("Email pegawai").fill(email);
  await page.getByLabel("Kata sandi", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Masuk ke DigiAsisten" }).click();
}

test("pegawai dapat chat dan admin dapat membuka pengelolaan", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle("DigiAsisten – Tanya KOMI | BBLSDM Komdigi Medan");
  await page.screenshot({ path: "test-results/digiasisten-login.png", fullPage: true });

  await page.getByLabel("Email pegawai").fill("pegawai@bblsdm.local");
  await page.getByLabel("Kata sandi", { exact: true }).fill("employee-password-aman");
  await page.getByRole("button", { name: "Masuk ke DigiAsisten" }).click();
  await expect(page.getByRole("heading", { name: "KOMI siap kapan pun Anda siap." })).toBeVisible();
  const sidebar = page.getByRole("complementary", { name: "Navigasi DigiAsisten" });
  await expect(sidebar).toBeVisible();
  await page.getByRole("button", { name: "Ciutkan sidebar" }).click();
  await expect(sidebar).toHaveClass(/is-collapsed/);
  await expect(sidebar).toHaveCSS("width", "76px");
  const accountBottomGap = await page.locator(".sidebar-account").evaluate(
    (element) => Math.round(window.innerHeight - element.getBoundingClientRect().bottom),
  );
  expect(accountBottomGap).toBe(0);
  await page.screenshot({ path: "test-results/digiasisten-sidebar-collapsed.png", fullPage: true });
  await page.getByRole("button", { name: "Perluas sidebar" }).click();

  await page.getByLabel("Pertanyaan untuk KOMI").fill("Apa rumus luas lingkaran?");
  await page.getByLabel("Kirim pertanyaan").click();
  await expect(page.getByText(/di luar cakupan DigiAsisten/i)).toBeVisible();
  await expect(page.locator(".user-bubble")).toContainText("Apa rumus luas lingkaran?");
  await expect(page.locator(".assistant-message")).toBeVisible();
  await page.screenshot({ path: "test-results/digiasisten-chat.png", fullPage: true });

  await page.getByLabel("Keluar").click();
  await login(page, "admin@bblsdm.local", "admin-password-aman");
  await page.getByRole("button", { name: "Administrasi" }).click();
  await expect(page.getByRole("heading", { name: "Administrasi DigiAsisten" })).toBeVisible();
  await expect(page.getByRole("tab", { name: "Akun pegawai" })).toBeVisible();
  await page.getByRole("tab", { name: "Audit log" }).click();
  await expect(page.getByRole("heading", { name: "Aktivitas keamanan terbaru" })).toBeVisible();
  await expect(page.locator("#admin-panel-audit tbody tr").first()).toBeVisible();
  await page.screenshot({ path: "test-results/digiasisten-admin.png", fullPage: true });
});

test("pegawai mendaftar dengan undangan dan dapat mengubah profil", async ({ page }) => {
  const email = `pegawai.e2e.${Date.now()}@bblsdm.local`;
  await login(page, "admin@bblsdm.local", "admin-password-aman");
  await page.getByRole("button", { name: "Administrasi" }).click();
  await page.getByRole("tab", { name: "Akun pegawai" }).click();
  await page.getByLabel("Email pegawai").fill(email);
  await page.getByRole("button", { name: "Buat kode undangan" }).click();
  const code = await page.locator(".invitation-result code").innerText();

  await page.getByLabel("Keluar").click();
  await page.getByRole("tab", { name: "Daftar dengan undangan" }).click();
  await page.screenshot({ path: "test-results/digiasisten-register.png", fullPage: true });
  await page.getByLabel("Nama lengkap").fill("Pegawai Uji E2E");
  await page.getByLabel("Email pegawai").fill(email);
  await page.getByLabel("Kode undangan").fill(code);
  await page.getByLabel("Kata sandi", { exact: true }).fill("KataSandiPegawai2026");
  await page.getByLabel("Ulangi kata sandi").fill("KataSandiPegawai2026");
  await page.getByRole("button", { name: "Aktifkan akun" }).click();
  await expect(page.getByRole("heading", { name: "KOMI siap kapan pun Anda siap." })).toBeVisible();

  await page.getByRole("button", { name: "Pengaturan" }).click();
  await expect(page.getByRole("heading", { name: "Pengaturan akun" })).toBeVisible();
  await page.getByLabel("Nama tampilan").fill("Pegawai E2E Diperbarui");
  await page.getByRole("button", { name: "Simpan perubahan" }).click();
  await expect(page.getByText("Profil berhasil diperbarui.")).toBeVisible();

  await page.getByRole("textbox", { name: "Kata sandi saat ini", exact: true }).fill("KataSandiPegawai2026");
  await page.getByRole("textbox", { name: "Kata sandi baru", exact: true }).fill("KataSandiBaru2026");
  await page.getByRole("textbox", { name: "Ulangi kata sandi baru", exact: true }).fill("KataSandiBerbeda2026");
  await expect(page.getByText("Kedua isian kata sandi baru belum sama.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Perbarui kata sandi" })).toBeDisabled();
  await page.getByRole("button", { name: "Tampilkan kata sandi baru" }).click();
  await expect(page.getByRole("textbox", { name: "Kata sandi baru", exact: true })).toHaveAttribute("type", "text");
  await page.getByRole("textbox", { name: "Ulangi kata sandi baru", exact: true }).fill("KataSandiBaru2026");
  await expect(page.getByText(/Kedua isian sudah sama/)).toBeVisible();
  await page.getByRole("button", { name: "Perbarui kata sandi" }).click();
  await expect(page.getByText("Kata sandi berhasil diganti.")).toBeVisible();
  await page.screenshot({ path: "test-results/digiasisten-settings.png", fullPage: true });
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Keluar dari semua perangkat" }).click();
  await expect(page.getByRole("heading", { name: "Selamat datang" })).toBeVisible();
  await login(page, email, "KataSandiBaru2026");
  await expect(page.getByRole("heading", { name: "KOMI siap kapan pun Anda siap." })).toBeVisible();
});

test("halaman pegawai responsif pada layar ponsel", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.screenshot({ path: "test-results/digiasisten-login-mobile.png", fullPage: true });
  await page.getByLabel("Email pegawai").fill("pegawai@bblsdm.local");
  await page.getByLabel("Kata sandi", { exact: true }).fill("employee-password-aman");
  await page.getByRole("button", { name: "Masuk ke DigiAsisten" }).click();
  await expect(page.getByRole("heading", { name: "KOMI siap kapan pun Anda siap." })).toBeVisible();
  await page.getByRole("button", { name: "Buka menu" }).click();
  const drawer = page.getByRole("complementary", { name: "Navigasi DigiAsisten" });
  await expect(drawer).toBeVisible();
  await expect(drawer).toHaveCSS("transform", "matrix(1, 0, 0, 1, 0, 0)");
  await page.screenshot({ path: "test-results/digiasisten-mobile-sidebar.png", fullPage: true });
  await page.getByRole("button", { name: "Tutup menu" }).click();
  await page.waitForTimeout(250);
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  expect(overflow).toBe(false);
  await page.screenshot({ path: "test-results/digiasisten-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Buka menu" }).click();
  const settingsDrawer = page.locator(".app-sidebar");
  await page.getByRole("button", { name: "Pengaturan" }).click();
  await expect(page.getByRole("heading", { name: "Pengaturan akun" })).toBeVisible();
  await expect(settingsDrawer).toHaveCSS("transform", "matrix(1, 0, 0, 1, -320, 0)");
  const settingsOverflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(settingsOverflow).toBe(false);
  await page.screenshot({ path: "test-results/digiasisten-settings-mobile.png", fullPage: true });

  for (const viewport of [
    { width: 360, height: 800 },
    { width: 820, height: 1180 },
  ]) {
    await page.setViewportSize(viewport);
    const hasOverflow = await page.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth,
    );
    expect(hasOverflow).toBe(false);
  }
  await page.screenshot({ path: "test-results/digiasisten-tablet.png", fullPage: true });
});

test("mode suara menutup sekali klik dan percakapan suara dapat dimulai", async ({ page }) => {
  await page.addInitScript(() => {
    class MockUtterance {
      constructor(text) {
        this.text = text;
        this.lang = "";
        this.rate = 1;
        this.pitch = 1;
      }
    }

    let activeUtterance = null;
    const synthesis = {
      paused: false,
      getVoices: () => [],
      speak: (utterance) => {
        activeUtterance = utterance;
        setTimeout(() => utterance.onstart?.(), 0);
      },
      cancel: () => {
        const previous = activeUtterance;
        activeUtterance = null;
        setTimeout(() => previous?.onerror?.({ error: "canceled" }), 0);
      },
      pause() { this.paused = true; },
      resume() { this.paused = false; },
    };

    class MockRecognition {
      constructor() { window.__lastRecognition = this; }
      start() { setTimeout(() => this.onstart?.(), 0); }
      stop() { setTimeout(() => this.onend?.(), 0); }
      abort() {
        setTimeout(() => {
          this.onerror?.({ error: "aborted" });
          this.onend?.();
        }, 0);
      }
    }

    Object.defineProperty(window, "speechSynthesis", { configurable: true, value: synthesis });
    Object.defineProperty(window, "SpeechSynthesisUtterance", { configurable: true, value: MockUtterance });
    Object.defineProperty(window, "SpeechRecognition", { configurable: true, value: MockRecognition });
  });

  await login(page, "pegawai@bblsdm.local", "employee-password-aman");
  await page.getByRole("button", { name: "Mulai dikte suara" }).click();
  await expect(page.getByRole("button", { name: "Hentikan dikte" })).toBeVisible();
  await page.evaluate(() => {
    const recognition = window.__lastRecognition;
    recognition.onresult?.({ results: [{ 0: { transcript: "siapa kepala balai" } }] });
    recognition.onend?.();
  });
  await expect(page.getByLabel("Pertanyaan untuk KOMI")).toHaveValue("siapa kepala balai");
  await expect(page.locator(".user-bubble")).toHaveCount(0);

  await page.getByRole("button", { name: "Bicara dengan KOMI" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole("heading", { name: "KOMI sedang mendengarkan" })).toBeVisible();
  await page.screenshot({ path: "test-results/digiasisten-voice-conversation.png", fullPage: true });
  await dialog.getByRole("button", { name: "Tutup mode suara" }).click();
  await expect(dialog).toHaveCount(0);
  await page.waitForTimeout(100);
  await expect(page.getByRole("dialog")).toHaveCount(0);

  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Bicara dengan KOMI" }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.screenshot({ path: "test-results/digiasisten-voice-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Tutup mode suara" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);

  await page.getByLabel("Pertanyaan untuk KOMI").fill("Apa rumus luas lingkaran?");
  await page.getByLabel("Kirim pertanyaan").click();
  await expect(page.getByText(/di luar cakupan DigiAsisten/i)).toBeVisible();
  await page.getByRole("button", { name: "Dengarkan" }).click();
  const playbackDialog = page.getByRole("dialog");
  await expect(playbackDialog).toBeVisible();
  await playbackDialog.getByRole("button", { name: "Jeda suara" }).click();
  await expect(playbackDialog.getByRole("heading", { name: "Jawaban dijeda" })).toBeVisible();
  await playbackDialog.getByRole("button", { name: "Lanjutkan suara" }).click();
  await expect(playbackDialog.getByRole("heading", { name: "KOMI sedang berbicara" })).toBeVisible();
  await page.getByRole("button", { name: "Tutup mode suara" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await page.waitForTimeout(100);
  await expect(page.getByRole("dialog")).toHaveCount(0);
});
