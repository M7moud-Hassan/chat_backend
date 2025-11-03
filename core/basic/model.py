from model_utils.models import TimeStampedModel
from django.db import models
from django.utils import timezone
class BaseModelManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False,is_active=True)
    def delete(self):
        self.update(is_deleted=True,deleted_at = timezone.now(),is_active=False)
    def restore(self):
        self.update(is_deleted=False,deleted_at = None)
    def hard_delete(self):
        super().delete()

class BaseModel(TimeStampedModel):
    is_deleted=models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    is_active=models.BooleanField(default=True)
    objects = BaseModelManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True
    
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()

    def hard_delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)

    def restore(self):
        self.is_deleted = False
        self.is_active = True
        self.deleted_at = None
        self.save()