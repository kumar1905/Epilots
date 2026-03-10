"""
epilots URL Configuration

The `urlpatterns` list routes URLs to views.
"""

from django.urls import re_path
from django.contrib import admin
from Remote_User import views as remoteuser
from epilots import settings
from Service_Provider import views as serviceprovider
from django.conf.urls.static import static

urlpatterns = [
    re_path(r'admin/', admin.site.urls),
    re_path(r'^$', remoteuser.login, name="login"),
    re_path(r'^logout/$', remoteuser.logout, name="logout"),
    re_path(r'^Register1/$', remoteuser.Register1, name="Register1"),
    re_path(r'^Predict_Landing_Type/$', remoteuser.Predict_Landing_Type, name="Predict_Landing_Type"),
    re_path(r'^ViewYourProfile/$', remoteuser.ViewYourProfile, name="ViewYourProfile"),

    # Dashboard and History
    re_path(r'^Dashboard/$', remoteuser.Dashboard, name="Dashboard"),
    re_path(r'^History/$', remoteuser.History, name="History"),
    re_path(r'^analysis/(?P<pred_id>\d+)/$', remoteuser.Analysis, name='analysis'),

    re_path(r'^serviceproviderlogin/$', serviceprovider.serviceproviderlogin, name="serviceproviderlogin"),
    re_path(r'View_Remote_Users/$', serviceprovider.View_Remote_Users, name="View_Remote_Users"),
    re_path(r'^charts/(?P<chart_type>\w+)', serviceprovider.charts, name="charts"),
    re_path(r'^charts1/(?P<chart_type>\w+)', serviceprovider.charts1, name="charts1"),
    re_path(r'^likeschart/(?P<like_chart>\w+)', serviceprovider.likeschart, name="likeschart"),
    re_path(r'^View_Prediction_Of_Flight_Landing_Type_Ratio/$', serviceprovider.View_Prediction_Of_Flight_Landing_Type_Ratio, name="View_Prediction_Of_Flight_Landing_Type_Ratio"),
    re_path(r'^train_model/$', serviceprovider.train_model, name="train_model"),
    re_path(r'^View_Prediction_Of_Flight_Landing_Type/$', serviceprovider.View_Prediction_Of_Flight_Landing_Type, name="View_Prediction_Of_Flight_Landing_Type"),
    re_path(r'^Download_Trained_DataSets/$', serviceprovider.Download_Trained_DataSets, name="Download_Trained_DataSets"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
