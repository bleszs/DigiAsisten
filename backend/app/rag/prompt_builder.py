"""Perakit prompt dan respons deterministik DigiAsisten/KOMI."""

from pathlib import Path

from app.rag.retriever import RetrievedChunk

_SYSTEM_PATH = Path(__file__).resolve().parent.parent / "prompts" / "system.md"

NOT_FOUND_ANSWER = (
    "Maaf, informasi tersebut belum tersedia di dokumen yang dapat saya akses. "
    "Silakan tanyakan kepada admin DigiAsisten agar dokumen resmi yang sesuai ditambahkan, "
    "atau periksa situs resmi BBLSDM Komdigi Medan."
)

OUT_OF_SCOPE_ANSWER = (
    "Maaf, pertanyaan itu berada di luar cakupan DigiAsisten. Saya hanya membantu "
    "informasi yang berkaitan dengan BBLSDM Komdigi Medan, seperti organisasi, pegawai, "
    "layanan, pelatihan, kegiatan, regulasi, SOP, dan data kantor yang telah diizinkan."
)

RESTRICTED_ANSWER = (
    "Maaf, saya tidak dapat menampilkan kata sandi, token, data pribadi sensitif, "
    "dokumen rahasia, atau isi basis data. Jika Anda memerlukan akses kedinasan, "
    "hubungi admin DigiAsisten melalui prosedur resmi."
)

GREETING_ANSWER = (
    "Halo, saya KOMI — KOMdigi Intelligence. Silakan tanyakan informasi tentang "
    "BBLSDM Komdigi Medan atau unggah gambar kantor/dokumen yang ingin dianalisis."
)


def build_capability_answer(question: str) -> str:
    """Jawaban bantuan yang cepat, spesifik, dan tidak memerlukan fakta dokumen."""
    lowered = question.lower()
    if "pegawai" in lowered or "jabatan" in lowered:
        return (
            "Bisa. Saya dapat mencari **nama, jabatan, unit kerja, atau jumlah pegawai** "
            "yang memang tercantum dalam dokumen resmi yang boleh Anda akses. Sebutkan nama, "
            "jabatan, atau unit yang ingin dicari. Saya tidak akan menampilkan data pribadi "
            "sensitif."
        )
    if any(term in lowered for term in ("gambar", "foto", "logo")):
        return (
            "Bisa. Lampirkan gambar PNG, JPEG, atau WebP, lalu tanyakan apa yang ingin "
            "diperiksa. Saya dapat membaca teks, mengenali logo/objek, dan menjelaskan "
            "fasilitas atau dokumen, tetapi tidak mengidentifikasi wajah seseorang."
        )
    if "dokumen" in lowered or "file" in lowered:
        return (
            "Bisa. Saya dapat menelusuri dan merangkum dokumen BBLSDM yang sudah dimasukkan "
            "admin serta menunjukkan sumbernya. Sebutkan topik, judul, atau periode dokumen "
            "yang Anda perlukan."
        )
    return (
        "Saya dapat membantu mencari informasi organisasi, pimpinan, pegawai yang diizinkan, "
        "layanan, pelatihan, regulasi, SOP, kegiatan, fasilitas, serta data kinerja/keuangan "
        "BBLSDM. Saya juga dapat membaca gambar dan dokumen. Berikan topik atau periode yang "
        "ingin diperiksa."
    )


def load_system_prompt() -> str:
    return _SYSTEM_PATH.read_text(encoding="utf-8")


def build_user_message(
    question: str,
    hits: list[RetrievedChunk],
    history: list[dict] | None = None,
    image_attached: bool = False,
    capability_question: bool = False,
) -> str:
    grouped: dict[str, dict] = {}
    for hit in hits:
        entry = grouped.setdefault(hit.doc_title, {"hit": hit, "contents": []})
        if hit.content not in entry["contents"]:
            entry["contents"].append(hit.content)

    context_parts = []
    for index, entry in enumerate(grouped.values(), start=1):
        hit = entry["hit"]
        header = f"[{index}] {hit.doc_title}"
        if hit.published_date:
            header += f" (tanggal dokumen: {hit.published_date})"
        if hit.era == "kominfo":
            header += " [dokumen era nama lama: BBPSDMP Kominfo Medan]"
        header += f" [akses: {hit.access_level}]"
        content = "\n\n".join(entry["contents"])
        context_parts.append(f"{header}\n{content}")

    context = "\n\n---\n\n".join(context_parts) or "Tidak ada potongan dokumen yang relevan."
    history_text = ""
    if history:
        lines = [f"{item['role']}: {item['content']}" for item in history[-6:]]
        history_text = "<riwayat_percakapan>\n" + "\n".join(lines) + "\n</riwayat_percakapan>\n\n"

    vision_instruction = ""
    if image_attached:
        vision_instruction = (
            "Sebuah gambar dilampirkan. Analisis hanya bagian yang relevan dengan kantor, "
            "dokumen, fasilitas, kegiatan, atau layanan BBLSDM. Bedakan jelas antara teks "
            "yang terlihat pada gambar dan fakta dari dokumen. Awali klaim visual dengan "
            "'Berdasarkan gambar'. Bila konteks dokumen kosong, JANGAN menulis [n] atau "
            "nomor sitasi apa pun.\n\n"
        )

    capability_instruction = ""
    if capability_question:
        capability_instruction = (
            "Pertanyaan pengguna membahas kemampuan KOMI. Jelaskan secara natural apa yang "
            "dapat dibantu dalam lingkup BBLSDM, lalu minta detail yang diperlukan. Jangan "
            "mengarang fakta pegawai atau dokumen tertentu. Jangan mengatakan informasi "
            "belum tersedia karena pengguna belum meminta fakta tertentu.\n\n"
        )

    closing_instruction = (
        "Jawab pertanyaan kemampuan secara langsung, singkat, dan membantu."
        if capability_question
        else "Jika tidak ada bukti yang cukup, katakan informasi belum tersedia."
    )

    return (
        f"{history_text}<konteks>\n{context}\n</konteks>\n\n"
        f"{vision_instruction}{capability_instruction}Pertanyaan pengguna: {question}\n\n"
        "Jawab sesuai aturan sistem. Gunakan penanda [n] untuk klaim yang berasal dari "
        f"konteks. {closing_instruction}"
    )


def citations_from_hits(hits: list[RetrievedChunk]) -> list[dict]:
    """Deduplikasi dokumen hasil retrieval untuk kartu sumber di UI."""
    seen: dict[str, dict] = {}
    for hit in hits:
        if hit.doc_title not in seen:
            seen[hit.doc_title] = {
                "doc_title": hit.doc_title,
                "source_url": hit.source_url,
                "published_date": hit.published_date,
                "category": hit.category,
                "access_level": hit.access_level,
            }
    return list(seen.values())
