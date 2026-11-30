from django import forms
from django.contrib.auth.models import Group, User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.text import slugify

from .models import (
    Advisor,
    Article,
    ArticleCategory,
    Category,
    CustomerProfile,
    HeroSlide,
    Property,
    SurveyBooking,
    WebSetting,
    WebsitePage,
)
from .roles import APP_ADMIN_GROUP


class PropertyForm(forms.ModelForm):
    advisor = forms.ModelChoiceField(
        queryset=Advisor.objects.all(), required=False, label='Advisor unit',
        empty_label='— Pilih advisor —',
        help_text='Pilih dari daftar advisor yang sudah ada, atau tambah advisor baru di bawah.',
    )
    advisor_baru_nama = forms.CharField(
        required=False, max_length=100, label='Nama advisor baru',
        help_text='Isi hanya kalau advisor belum terdaftar. Kosongkan bila memilih dari daftar.',
    )
    advisor_baru_jabatan = forms.CharField(
        required=False, max_length=120, label='Jabatan advisor baru',
        initial='Senior Property Advisor Agang',
    )
    advisor_baru_pengalaman = forms.CharField(
        required=False, max_length=100, label='Pengalaman advisor baru',
        initial='Pengalaman 4 Tahun · Area Makassar',
    )
    advisor_baru_whatsapp = forms.CharField(
        required=False, max_length=30, label='WhatsApp advisor baru',
        help_text='Format 628xxxxxxxxxx. Kosong = pakai nomor website.',
    )
    advisor_baru_foto = forms.ImageField(required=False, label='Foto advisor baru')

    class Meta:
        model = Property
        fields = (
            'kategori', 'nama_cluster', 'nama_properti', 'kode_properti',
            'kota', 'lokasi_detail', 'harga', 'harga_coret', 'estimasi_cicilan',
            'suku_bunga', 'dp_min', 'dp_max', 'tenor_min', 'tenor_max',
            'badge_status', 'badge_kedua', 'badge_ketiga', 'status_legalitas',
            'status_penjualan', 'gambar_utama', 'deskripsi_singkat',
            'deskripsi_panjang', 'youtube_video_url', 'jumlah_lantai',
            'kamar_tidur', 'kamar_mandi', 'luas_bangunan', 'luas_tanah',
            'arah_hadap', 'daftar_furnitur', 'fasilitas_lingkungan',
            'status_kepemilikan', 'daya_listrik', 'sumber_air', 'pondasi',
            'struktur_dinding', 'kusen_jendela', 'lantai_utama', 'sanitari_km',
            'rangka_atap', 'lebar_jalan_row', 'ulasan_investasi', 'tampil_di_home',
            'advisor',
        )
        widgets = {
            'deskripsi_singkat': forms.Textarea(attrs={'rows': 4}),
            'deskripsi_panjang': forms.Textarea(attrs={'rows': 5}),
            'daftar_furnitur': forms.Textarea(attrs={'rows': 3}),
            'fasilitas_lingkungan': forms.Textarea(attrs={'rows': 3}),
            'ulasan_investasi': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'kategori': 'Kategori properti', 'nama_cluster': 'Nama cluster',
            'nama_properti': 'Nama properti', 'kode_properti': 'Kode properti',
            'kota': 'Kota', 'lokasi_detail': 'Lokasi detail', 'harga': 'Harga (Rp)',
            'harga_coret': 'Harga sebelum promo (opsional)',
            'estimasi_cicilan': 'Teks estimasi cicilan', 'badge_status': 'Badge utama',
            'suku_bunga': 'Suku bunga fix saat ini (% per tahun)',
            'dp_min': 'DP minimum (%)', 'dp_max': 'DP maksimum (%)',
            'tenor_min': 'Tenor minimum (tahun)', 'tenor_max': 'Tenor maksimum (tahun)',
            'badge_kedua': 'Badge kedua', 'badge_ketiga': 'Badge ketiga',
            'status_legalitas': 'Status unit / legalitas',
            'status_penjualan': 'Status penjualan', 'gambar_utama': 'Foto utama',
            'deskripsi_singkat': 'Deskripsi singkat',
            'deskripsi_panjang': 'Deskripsi lengkap',
            'youtube_video_url': 'Tautan video YouTube',
            'jumlah_lantai': 'Jumlah lantai', 'kamar_tidur': 'Kamar tidur',
            'kamar_mandi': 'Kamar mandi', 'luas_bangunan': 'Luas bangunan (m²)',
            'luas_tanah': 'Luas tanah (m²)', 'arah_hadap': 'Arah hadap',
            'daftar_furnitur': 'Furnitur (pisahkan dengan koma)',
            'fasilitas_lingkungan': 'Fasilitas lingkungan (pisahkan dengan koma)',
            'status_kepemilikan': 'Status kepemilikan', 'daya_listrik': 'Daya listrik',
            'sumber_air': 'Sumber air bersih', 'pondasi': 'Pondasi',
            'struktur_dinding': 'Struktur dinding', 'kusen_jendela': 'Kusen dan jendela',
            'lantai_utama': 'Lantai utama', 'sanitari_km': 'Sanitasi kamar mandi',
            'rangka_atap': 'Rangka dan penutup atap',
            'lebar_jalan_row': 'Lebar jalan (ROW)',
            'ulasan_investasi': 'Ulasan dan nilai investasi',
            'tampil_di_home': 'Tampilkan di halaman beranda',
            'advisor': 'Advisor unit',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['tampil_di_home'].widget.attrs['class'] = 'admin-check'

    def save(self, commit=True):
        instance = super().save(commit=False)
        nama = (self.cleaned_data.get('advisor_baru_nama') or '').strip()
        if nama:
            instance.advisor = Advisor.objects.create(
                nama=nama,
                jabatan=(self.cleaned_data.get('advisor_baru_jabatan') or '').strip() or 'Senior Property Advisor Agang',
                pengalaman=(self.cleaned_data.get('advisor_baru_pengalaman') or '').strip(),
                whatsapp=(self.cleaned_data.get('advisor_baru_whatsapp') or '').strip(),
                foto=self.cleaned_data.get('advisor_baru_foto') or None,
            )
        if commit:
            instance.save()
            self.save_m2m()
        return instance

    def clean(self):
        cleaned = super().clean()
        dp_min, dp_max = cleaned.get('dp_min'), cleaned.get('dp_max')
        tenor_min, tenor_max = cleaned.get('tenor_min'), cleaned.get('tenor_max')
        if dp_min is not None and dp_min < 1:
            self.add_error('dp_min', 'DP minimum minimal 1%.')
        if dp_max is not None and dp_max > 90:
            self.add_error('dp_max', 'DP maksimum tidak boleh melebihi 90%.')
        if dp_min is not None and dp_max is not None and dp_min >= dp_max:
            self.add_error('dp_max', 'DP maksimum harus lebih besar dari DP minimum.')
        if tenor_min is not None and tenor_min < 1:
            self.add_error('tenor_min', 'Tenor minimum minimal 1 tahun.')
        if tenor_max is not None and tenor_max > 40:
            self.add_error('tenor_max', 'Tenor maksimum tidak boleh melebihi 40 tahun.')
        if tenor_min is not None and tenor_max is not None and tenor_min >= tenor_max:
            self.add_error('tenor_max', 'Tenor maksimum harus lebih besar dari tenor minimum.')
        return cleaned


class PropertyCategoryForm(forms.ModelForm):
    slug = forms.SlugField(required=False, help_text='Boleh dikosongkan agar dibuat otomatis.')

    class Meta:
        model = Category
        fields = ('nama_kategori', 'slug')
        labels = {'nama_kategori': 'Nama kategori properti', 'slug': 'Slug kategori'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'

    def clean_slug(self):
        slug = self.cleaned_data.get('slug') or slugify(self.cleaned_data.get('nama_kategori', ''))
        base_slug = slug or 'properti'
        slug = base_slug
        suffix = 2
        while Category.objects.filter(slug=slug).exclude(pk=self.instance.pk).exists():
            slug = f'{base_slug}-{suffix}'
            suffix += 1
        return slug


class AdminUserForm(forms.ModelForm):
    ROLE_CUSTOMER = 'customer'
    ROLE_APP_ADMIN = 'app_admin'

    account_role = forms.ChoiceField(
        label='Jenis akun',
        choices=((ROLE_CUSTOMER, 'Pelanggan'),),
    )
    no_telepon = forms.CharField(label='Nomor telepon / WhatsApp', required=False, max_length=20)
    alamat = forms.CharField(label='Alamat', required=False, widget=forms.Textarea(attrs={'rows': 3}))
    foto_profil = forms.ImageField(label='Foto profil', required=False)
    password = forms.CharField(
        label='Password baru', required=False,
        widget=forms.PasswordInput(render_value=False),
        help_text='Saat membuat akun wajib diisi; saat mengedit, kosongkan jika tidak ingin mengganti password.',
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'is_active')
        labels = {
            'username': 'Username', 'first_name': 'Nama depan',
            'last_name': 'Nama belakang', 'email': 'Email',
            'is_active': 'Akun aktif',
        }

    def __init__(self, *args, **kwargs):
        self.can_manage_admins = kwargs.pop('can_manage_admins', False)
        super().__init__(*args, **kwargs)
        self.fields['account_role'].choices = [(self.ROLE_CUSTOMER, 'Pelanggan')]
        if self.can_manage_admins:
            self.fields['account_role'].choices.append((self.ROLE_APP_ADMIN, 'Admin Aplikasi'))
        if self.instance and self.instance.pk:
            if self.instance.groups.filter(name=APP_ADMIN_GROUP).exists():
                self.fields['account_role'].initial = self.ROLE_APP_ADMIN
            else:
                self.fields['account_role'].initial = self.ROLE_CUSTOMER
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['is_active'].widget.attrs['class'] = 'admin-check'
        profile = None
        if self.instance and self.instance.pk:
            profile = CustomerProfile.objects.filter(user=self.instance).first()
        if profile:
            self.fields['no_telepon'].initial = profile.no_telepon
            self.fields['alamat'].initial = profile.alamat
            self.fields['foto_profil'].initial = profile.foto_profil
        if not self.instance.pk:
            self.fields['password'].required = True

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not password and not self.instance.pk:
            raise forms.ValidationError('Password wajib diisi untuk akun baru.')
        if password:
            try:
                validate_password(password, self.instance if self.instance.pk else None)
            except ValidationError as exc:
                raise forms.ValidationError(exc.messages)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        # Admin aplikasi memakai dashboard internal dan tidak mendapat akses /admin/.
        user.is_staff = False
        user.is_superuser = False
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        if commit:
            user.save()
            if self.can_manage_admins:
                app_admin_group, _ = Group.objects.get_or_create(name=APP_ADMIN_GROUP)
                if self.cleaned_data.get('account_role') == self.ROLE_APP_ADMIN:
                    user.groups.add(app_admin_group)
                else:
                    user.groups.remove(app_admin_group)
            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            profile.no_telepon = self.cleaned_data.get('no_telepon', '')
            profile.alamat = self.cleaned_data.get('alamat', '')
            if 'foto_profil' in self.changed_data:
                profile.foto_profil = self.cleaned_data.get('foto_profil') or None
            profile.save()
        return user


class SurveyBookingForm(forms.ModelForm):
    class Meta:
        model = SurveyBooking
        fields = (
            'properti', 'user', 'nama_pemohon', 'no_whatsapp',
            'tanggal_survei', 'sesi_waktu', 'catatan', 'status',
        )
        widgets = {
            'tanggal_survei': forms.DateInput(attrs={'type': 'date'}),
            'catatan': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'properti': 'Properti', 'user': 'Akun pelanggan (opsional)',
            'nama_pemohon': 'Nama pemohon', 'no_whatsapp': 'Nomor WhatsApp',
            'tanggal_survei': 'Tanggal survei', 'sesi_waktu': 'Sesi waktu',
            'catatan': 'Catatan', 'status': 'Status survei',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['user'].required = False
        self.fields['user'].queryset = User.objects.filter(is_superuser=False).order_by('username')


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ('judul', 'slug', 'ringkasan', 'isi', 'gambar_utama', 'kategori', 'status')
        widgets = {
            'ringkasan': forms.Textarea(attrs={'rows': 3}),
            'isi': forms.Textarea(attrs={'rows': 12, 'class': 'admin-input summernote-editor'}),
        }
        labels = {
            'judul': 'Judul artikel',
            'slug': 'Slug (kosongkan untuk dibuat otomatis)',
            'ringkasan': 'Deskripsi artikel',
            'isi': 'Isi artikel',
            'gambar_utama': 'Gambar artikel',
            'kategori': 'Kategori artikel',
            'status': 'Status artikel',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['isi'].widget.attrs['class'] = 'admin-input summernote-editor'
        self.fields['kategori'].required = False
        self.fields['slug'].required = False
        self.fields['gambar_utama'].required = False


class WebsitePageForm(forms.ModelForm):
    class Meta:
        model = WebsitePage
        fields = ('judul', 'slug', 'ringkasan', 'isi', 'status')
        widgets = {
            'ringkasan': forms.Textarea(attrs={'rows': 3}),
            'isi': forms.Textarea(attrs={'rows': 12, 'class': 'admin-input summernote-editor'}),
        }
        labels = {
            'judul': 'Nama halaman',
            'slug': 'Slug (kosongkan untuk dibuat otomatis)',
            'ringkasan': 'Deskripsi singkat (opsional)',
            'isi': 'Isi halaman',
            'status': 'Status halaman',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['isi'].widget.attrs['class'] = 'admin-input summernote-editor'
        self.fields['slug'].required = False


class ArticleCategoryForm(forms.ModelForm):
    class Meta:
        model = ArticleCategory
        fields = ('nama_kategori', 'slug', 'deskripsi')
        widgets = {'deskripsi': forms.Textarea(attrs={'rows': 3})}
        labels = {
            'nama_kategori': 'Nama kategori',
            'slug': 'Slug kategori (opsional)',
            'deskripsi': 'Deskripsi kategori',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['slug'].required = False


class HeroSlideForm(forms.ModelForm):
    class Meta:
        model = HeroSlide
        fields = (
            'tagline',
            'judul',
            'judul_aksen',
            'deskripsi',
            'gambar',
            'label_tombol',
            'urutan',
            'aktif',
        )
        widgets = {'deskripsi': forms.Textarea(attrs={'rows': 4})}
        labels = {
            'tagline': 'Label kecil',
            'judul': 'Judul utama',
            'judul_aksen': 'Judul aksen (baris emas)',
            'deskripsi': 'Deskripsi slide',
            'gambar': 'Gambar background',
            'label_tombol': 'Teks tombol',
            'urutan': 'Urutan tampil',
            'aktif': 'Tampilkan slide ini di halaman utama',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'admin-check' if name == 'aktif' else 'admin-input'


class WebSettingForm(forms.ModelForm):
    class Meta:
        model = WebSetting
        fields = (
            'nama_website',
            'tagline',
            'logo',
            'favicon',
            'email_kontak',
            'telepon_kontak',
            'whatsapp',
            'alamat',
            'instagram_url',
            'facebook_url',
            'youtube_url',
            'deskripsi_seo',
            'teks_footer',
        )
        widgets = {
            'alamat': forms.Textarea(attrs={'rows': 3}),
            'deskripsi_seo': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'nama_website': 'Nama website',
            'tagline': 'Tagline',
            'logo': 'Logo website',
            'favicon': 'Favicon website',
            'email_kontak': 'Email kontak',
            'telepon_kontak': 'Telepon kontak',
            'whatsapp': 'Nomor WhatsApp',
            'alamat': 'Alamat kantor',
            'instagram_url': 'URL Instagram',
            'facebook_url': 'URL Facebook',
            'youtube_url': 'URL YouTube',
            'deskripsi_seo': 'Deskripsi SEO default',
            'teks_footer': 'Teks hak cipta footer',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['logo'].help_text = 'Logo ini tampil di brand/header, footer, dan panel admin.'
        self.fields['favicon'].help_text = 'Ikon tab browser. Unggah PNG persegi atau ICO.'


class AdvisorForm(forms.ModelForm):
    class Meta:
        model = Advisor
        fields = ('nama', 'jabatan', 'pengalaman', 'whatsapp', 'foto', 'aktif')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'admin-input'
        self.fields['aktif'].widget.attrs['class'] = 'admin-check'
