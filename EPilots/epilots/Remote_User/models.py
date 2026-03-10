from django.db import models
from django.db.models import CASCADE


class ClientRegister_Model(models.Model):
    username = models.CharField(max_length=30)
    email = models.EmailField(max_length=50)
    password = models.CharField(max_length=20)
    phoneno = models.CharField(max_length=15)
    country = models.CharField(max_length=30)
    state = models.CharField(max_length=30)
    city = models.CharField(max_length=30)
    address = models.TextField()
    gender = models.CharField(max_length=10)


class epilots_landing_type(models.Model):

    Activity_Id = models.CharField(max_length=100)
    Landing_Airport = models.TextField()
    Airline_Name = models.TextField()
    Operating_Airline_IATA_Code = models.CharField(max_length=10)
    Landing_Date = models.CharField(max_length=50)
    Published_Airline = models.TextField()
    Published_Airline_IATA_Code = models.CharField(max_length=10)
    GEO_Summary = models.CharField(max_length=100)
    GEO_Region = models.CharField(max_length=100)
    Landing_Aircraft_Type = models.CharField(max_length=100)
    Aircraft_Body_Type = models.CharField(max_length=100)
    Aircraft_Manufacturer = models.TextField()
    Aircraft_Model = models.TextField()
    Aircraft_Version = models.CharField(max_length=100)
    Landing_Count = models.CharField(max_length=50)
    Total_Landed_Weight = models.CharField(max_length=50)
    Prediction = models.CharField(max_length=50)

    # New Analytics Fields
    Confidence_Score = models.FloatField(default=0.0)
    Risk_Level = models.CharField(max_length=50, default='Low')
    Stability_Score = models.FloatField(default=0.0)
    Weight_Impact = models.FloatField(default=0.0)
    Hard_Landing_Prob = models.FloatField(default=0.0)
    Soft_Landing_Prob = models.FloatField(default=0.0)
    Timestamp = models.DateTimeField(auto_now_add=True)


class detection_accuracy(models.Model):
    names = models.CharField(max_length=100)
    ratio = models.CharField(max_length=100)


class detection_ratio(models.Model):
    names = models.CharField(max_length=100)
    ratio = models.CharField(max_length=100)