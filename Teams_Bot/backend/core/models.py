from django.db import models

class ApplicationCatalog(models.Model):
    app_name = models.CharField(max_length=255, unique=True)
    version = models.TextField(blank=True)
    description = models.TextField(blank=True)


    def version_list(self):
        return [v.strip() for v in (self.version or "").split(',') if v.strip()]

class InstallLog(models.Model):
    user_prompt= models.TextField(blank=True)
    app= models.ForeignKey(ApplicationCatalog, null=True, blank=True, on_delete=models.SET_NULL)  
    version= models.CharField(max_length=50, blank=True)  
    status= models.CharField(max_length=50)  # Installed / Requested / Failed / Answered
    timestamp= models.DateTimeField(auto_now_add=True)
    