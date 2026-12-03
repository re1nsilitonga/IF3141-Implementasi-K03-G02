def migrate(cr, version):
    # Dokumen lama: nama berkas yang tersimpan adalah nama asli unggahan.
    # Nama lama dibiarkan apa adanya; penamaan baku berlaku untuk unggahan baru.
    cr.execute("""
        UPDATE hizwell_dokumen
           SET nama_berkas_asli = nama_berkas
         WHERE nama_berkas_asli IS NULL
    """)
