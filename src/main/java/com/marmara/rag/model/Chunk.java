package com.marmara.rag.model;

/**
 * Veri setindeki tek bir metin parçasını (chunk) temsil eder.
 * Bu sınıf chunks.json dosyasının temel yapısı, o yüzden oluşturdum
 */
public class Chunk {
    
    private String docId;       // Kaynak belgenin ID'si ("mazeret_sinav_yonergesi.txt")
    private String sectionId;   // Belge içindeki bölüm ("Madde 5")
    private int chunkId;      // Bu belgedeki kaçıncı parça olduğu (0, 1, 2...)
    private String text;        // Parçanın asıl metni
    private int startOffset;  // Metnin belgedeki başlangıç karakter indeksi
    private int endOffset;    // Metnin belgedeki bitiş karakter indeksi

    // Jackson (JSON kütüphanesi) için boş yapıcı (constructor)
    public Chunk() {}

    // Kullanım için dolu yapıcı
    public Chunk(String docId, String sectionId, int chunkId, String text, int startOffset, int endOffset) {
        this.docId = docId;
        this.sectionId = sectionId;
        this.chunkId = chunkId;
        this.text = text;
        this.startOffset = startOffset;
        this.endOffset = endOffset;
    }

    // --- Getters ve Setters ---
    // Jackson'ın JSON'a çevirmesi/JSON'dan okuması için bunlar gerekli

    public String getDocId() { return docId; }
    public void setDocId(String docId) { this.docId = docId; }

    public String getSectionId() { return sectionId; }
    public void setSectionId(String sectionId) { this.sectionId = sectionId; }

    public int getChunkId() { return chunkId; }
    public void setChunkId(int chunkId) { this.chunkId = chunkId; }

    public String getText() { return text; }
    public void setText(String text) { this.text = text; }

    public int getStartOffset() { return startOffset; }
    public void setStartOffset(int startOffset) { this.startOffset = startOffset; }

    public int getEndOffset() { return endOffset; }
    public void setEndOffset(int endOffset) { this.endOffset = endOffset; }
}