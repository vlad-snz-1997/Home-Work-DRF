from django.contrib import admin
from .models import Advertisement

# admin  Token - 6779e27f2edee61399d75df5aa23d4dbdc165984
#  vlad Token - 68a7bf69cd62b2262d558b180e243f9846b6dbb2
#  user3 48cc3647bf5039b6a801d6b4683b5abe51c28855
@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'creator', 'created_at', 'updated_at')
    list_filter = ('status',)          # фильтр по статусам будет сразу работать
    search_fields = ('title',)