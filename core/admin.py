from django.contrib import admin

from .models import Trait, Profile, ProfileTrait


@admin.register(Trait)
class TraitAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


class ProfileTraitInline(admin.TabularInline):
    model = ProfileTrait
    extra = 1


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProfileTraitInline]
