from django.db import models


class Region(models.Model):
    name = models.CharField(max_length=100, unique=True)
    # Rough center point of the region, used to position it on the map
    latitude = models.FloatField()
    longitude = models.FloatField()
    # We'll optionally store the full boundary shape later for PostGIS use
    geojson_boundary = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.name


class Event(models.Model):
    CATEGORY_CHOICES = [
        ('accident', 'Accident'),
        ('security', 'Security / Abduction'),
        ('protest', 'Protest / Civic Unrest'),
        ('natural_disaster', 'Natural Disaster'),
        ('health', 'Health / Disease'),
        ('other', 'Other'),
    ]

    CASUALTY_STATUS_CHOICES = [
        ('', '— Not applicable —'),
        ('killed', 'Killed'),
        ('missing', 'Missing / Disappeared'),
        ('wounded', 'Wounded'),
        ('abducted', 'Abducted'),
    ]

    title = models.CharField(max_length=255)
    title_sw = models.CharField(max_length=255, blank=True, verbose_name='Title (Swahili)')
    description = models.TextField(blank=True)
    description_sw = models.TextField(blank=True, verbose_name='Description (Swahili)')

    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    casualty_status = models.CharField(max_length=20, choices=CASUALTY_STATUS_CHOICES, blank=True)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='events')

    latitude = models.FloatField()
    longitude = models.FloatField()

    source_url = models.URLField(max_length=500, blank=True)
    secondary_source_url = models.URLField(max_length=500, blank=True, verbose_name='Additional source (e.g. tweet/X post)')
    auto_promoted = models.BooleanField(default=False, help_text='True if this event was created by an automated script rather than manual review')
    date_occurred = models.DateField()
    date_reported = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date_occurred']

    def __str__(self):
        return f"{self.title} ({self.region.name})"

class PendingArticle(models.Model):
    SOURCE_CHOICES = [
        ('thechanzo', 'The Chanzo'),
        ('jambotv', 'Jambo TV'),
    ]

    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    title = models.CharField(max_length=500)
    link = models.URLField(max_length=500, unique=True)  # prevents the same article being pulled in twice
    summary = models.TextField(blank=True)
    published_date = models.DateTimeField(null=True, blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)  # True once reviewed and either promoted or dismissed

    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return self.title

class PendingVictimRecord(models.Model):
    STATUS_CHOICES = [
        ('killed', 'Aliuwawa (Killed)'),
        ('missing', 'Hajulikani Alipo (Missing/Disappeared)'),
        ('wounded', 'Alijeruhiwa (Wounded)'),
    ]

    first_name = models.CharField(max_length=100)
    surname_initial = models.CharField(max_length=5, blank=True)  # anonymized, per your request
    region_name = models.CharField(max_length=100, blank=True)
    age = models.CharField(max_length=10, blank=True)  # source uses "—" for unknown, so kept as text
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    detail_url = models.URLField(max_length=500, unique=True)
    fetched_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-fetched_at']

    def __str__(self):
        return f"{self.first_name} {self.surname_initial} — {self.status}"

class YearlyStatistic(models.Model):
    SOURCE_CHOICES = [
        ('nbs_police', 'NBS / Tanzania Police Force'),
        ('tanzania_watch', 'Tanzania Watch (documented events)'),
    ]
    CATEGORY_CHOICES = [
        ('murder', 'Murder'),
        ('extrajudicial_killing', 'Extrajudicial Killing'),
        ('abduction', 'Abduction'),
    ]
    year = models.IntegerField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    count = models.IntegerField()
    source_url = models.URLField(max_length=500, blank=True)

    class Meta:
        unique_together = ('year', 'source', 'category')

    def __str__(self):
        return f"{self.year} - {self.get_source_display()} - {self.get_category_display()}: {self.count}"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    message = models.TextField()
    related_event_url = models.URLField(max_length=500, blank=True, help_text='Optional: link to the specific event/page this concerns')
    submitted_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.name or 'Anonymous'} — {self.submitted_at.strftime('%Y-%m-%d')}"