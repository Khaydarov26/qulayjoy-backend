"""
Multilingual model mixins for Uzbek and Russian language support.
These mixins provide standardized multilingual field patterns for the QulayJoy project.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class MultilingualNameMixin(models.Model):
    """
    Mixin for models that need multilingual name fields.
    Provides name_uz (Uzbek) and name_ru (Russian) fields with fallback logic.
    """
    name_uz = models.CharField(max_length=120, verbose_name=_("Name (Uzbek)"), default="")
    name_ru = models.CharField(max_length=120, verbose_name=_("Name (Russian)"), default="")
    
    class Meta:
        abstract = True
    
    def get_name(self, language_code=None):
        """
        Get name in specified language with fallback logic.
        
        Args:
            language_code: 'uz', 'ru', or None for current language
            
        Returns:
            str: Name in requested language or fallback
        """
        if language_code == 'uz':
            return self.name_uz
        elif language_code == 'ru':
            return self.name_ru
        else:
            # Use current language or fallback to Uzbek
            from django.utils import translation
            current_lang = translation.get_language()
            if current_lang == 'ru':
                return self.name_ru
            else:
                return self.name_uz
    
    def __str__(self):
        return self.get_name()


class MultilingualDescriptionMixin(models.Model):
    """
    Mixin for models that need multilingual description fields.
    Provides description_uz and description_ru fields.
    """
    description_uz = models.TextField(blank=True, verbose_name=_("Description (Uzbek)"), default="")
    description_ru = models.TextField(blank=True, verbose_name=_("Description (Russian)"), default="")
    
    class Meta:
        abstract = True
    
    def get_description(self, language_code=None):
        """
        Get description in specified language with fallback logic.
        
        Args:
            language_code: 'uz', 'ru', or None for current language
            
        Returns:
            str: Description in requested language or fallback
        """
        if language_code == 'uz':
            return self.description_uz
        elif language_code == 'ru':
            return self.description_ru
        else:
            # Use current language or fallback to Uzbek
            from django.utils import translation
            current_lang = translation.get_language()
            if current_lang == 'ru':
                return self.description_ru
            else:
                return self.description_uz


class MultilingualTitleMixin(models.Model):
    """
    Mixin for models that need multilingual title fields.
    Provides title_uz and title_ru fields.
    """
    title_uz = models.CharField(max_length=200, verbose_name=_("Title (Uzbek)"), default="")
    title_ru = models.CharField(max_length=200, verbose_name=_("Title (Russian)"), default="")
    
    class Meta:
        abstract = True
    
    def get_title(self, language_code=None):
        """
        Get title in specified language with fallback logic.
        
        Args:
            language_code: 'uz', 'ru', or None for current language
            
        Returns:
            str: Title in requested language or fallback
        """
        if language_code == 'uz':
            return self.title_uz
        elif language_code == 'ru':
            return self.title_ru
        else:
            # Use current language or fallback to Uzbek
            from django.utils import translation
            current_lang = translation.get_language()
            if current_lang == 'ru':
                return self.title_ru
            else:
                return self.title_uz


class MultilingualAddressMixin(models.Model):
    """
    Mixin for models that need multilingual address fields.
    Provides address_uz and address_ru fields.
    """
    address_uz = models.CharField(max_length=255, verbose_name=_("Address (Uzbek)"), default="")
    address_ru = models.CharField(max_length=255, verbose_name=_("Address (Russian)"), default="")
    
    class Meta:
        abstract = True
    
    def get_address(self, language_code=None):
        """
        Get address in specified language with fallback logic.
        
        Args:
            language_code: 'uz', 'ru', or None for current language
            
        Returns:
            str: Address in requested language or fallback
        """
        if language_code == 'uz':
            return self.address_uz
        elif language_code == 'ru':
            return self.address_ru
        else:
            # Use current language or fallback to Uzbek
            from django.utils import translation
            current_lang = translation.get_language()
            if current_lang == 'ru':
                return self.address_ru
            else:
                return self.address_uz


class MultilingualChoiceMixin:
    """
    Mixin for providing multilingual choice fields.
    This is a utility mixin for creating multilingual choice tuples.
    """
    
    @classmethod
    def create_multilingual_choices(cls, choices_dict):
        """
        Create multilingual choice tuples from a dictionary.
        
        Args:
            choices_dict: Dict with structure:
                {
                    'value': {
                        'uz': 'Uzbek text',
                        'ru': 'Russian text'
                    }
                }
        
        Returns:
            tuple: Django choice tuples with (value, value) format
        """
        result = []
        for value, translations in choices_dict.items():
            # Return (value, value) for Django choices - the display logic is handled by get_choice_display
            result.append((value, value))
        return tuple(result)
    
    @classmethod
    def create_multilingual_choices_with_dict(cls, choices_dict):
        """
        Create both Django choices and store original dict for display purposes.
        
        Returns:
            tuple: (django_choices, original_dict)
        """
        django_choices = cls.create_multilingual_choices(choices_dict)
        return django_choices, choices_dict
    
    @staticmethod
    def get_choice_display(choices_dict, value, language_code=None):
        """
        Get display text for a choice value in specified language.
        
        Args:
            choices_dict: Original choices dictionary
            value: The choice value
            language_code: 'uz', 'ru', or None for current language
            
        Returns:
            str: Display text in requested language
        """
        if language_code == 'uz':
            lang_key = 'uz'
        elif language_code == 'ru':
            lang_key = 'ru'
        else:
            # Use current language or fallback to Uzbek
            from django.utils import translation
            current_lang = translation.get_language()
            lang_key = 'ru' if current_lang == 'ru' else 'uz'
        
        if value in choices_dict:
            translations = choices_dict[value]
            if isinstance(translations, dict):
                return translations.get(lang_key, translations.get('uz', str(value)))
        
        return str(value)
