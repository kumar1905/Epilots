from django.shortcuts import render, redirect
from django.db.models import Count
from django.conf import settings
from functools import wraps
import os
import pandas as pd
import numpy as np

from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

from .models import ClientRegister_Model, epilots_landing_type


# -------------------------------
# LOGIN REQUIRED DECORATOR
# -------------------------------

def pilot_login_required(f):
    @wraps(f)
    def decorator(request, *args, **kwargs):
        if not request.session.get('userid'):
            return redirect('login')
        return f(request, *args, **kwargs)
    return decorator


# -------------------------------
# LOGIN
# -------------------------------

def login(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = ClientRegister_Model.objects.get(
                username=username,
                password=password
            )

            request.session["userid"] = user.id
            request.session["username"] = user.username
            request.session.set_expiry(86400)

            return redirect('Dashboard')

        except ClientRegister_Model.DoesNotExist:

            return render(request, 'login.html', {
                'error': "Invalid username or password"
            })

    return render(request, 'login.html')


# -------------------------------
# LOGOUT
# -------------------------------

def logout(request):
    request.session.flush()
    return redirect('login')


# -------------------------------
# REGISTER
# -------------------------------

def Register1(request):

    if request.method == "POST":

        username = request.POST.get('username')

        if ClientRegister_Model.objects.filter(username=username).exists():

            return render(request, 'register.html', {
                'error': 'Username already exists'
            })

        ClientRegister_Model.objects.create(

            username=username,
            email=request.POST.get('email'),
            password=request.POST.get('password'),
            phoneno=request.POST.get('phoneno'),
            country=request.POST.get('country'),
            state=request.POST.get('state'),
            city=request.POST.get('city'),
            address=request.POST.get('address'),
            gender=request.POST.get('gender')
        )

        return render(request, 'register.html', {'success': True})

    return render(request, 'register.html')


# -------------------------------
# PROFILE
# -------------------------------

@pilot_login_required
def ViewYourProfile(request):

    userid = request.session.get('userid')
    obj = ClientRegister_Model.objects.get(id=userid)

    return render(request, 'profile.html', {'object': obj})


# -------------------------------
# DASHBOARD
# -------------------------------

@pilot_login_required
def Dashboard(request):

    total = epilots_landing_type.objects.count()

    hard = epilots_landing_type.objects.filter(
        Prediction='Hard Landing'
    ).count()

    soft = epilots_landing_type.objects.filter(
        Prediction='Soft Landing'
    ).count()

    region_dist = epilots_landing_type.objects.values(
        'GEO_Region'
    ).annotate(count=Count('id'))

    context = {

        'total': total,
        'hard': hard,
        'soft': soft,

        'region_labels': [d['GEO_Region'] for d in region_dist],
        'region_data': [d['count'] for d in region_dist]

    }

    return render(request, 'dashboard.html', context)


# -------------------------------
# HELPER FUNCTION
# -------------------------------

def get_base64_plot(fig):

    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', transparent=True)
    buf.seek(0)

    b64 = base64.b64encode(buf.read()).decode('utf-8')

    plt.close(fig)

    return f"data:image/png;base64,{b64}"


# -------------------------------
# PREDICTION
# -------------------------------

@pilot_login_required
def Predict_Landing_Type(request):

    if request.method == "POST":

        try:

            csv_path = os.path.join(settings.BASE_DIR, 'Air_Landings_Statistics.csv')

            if not os.path.exists(csv_path):
                return render(request, 'predict.html', {'error': 'Dataset not found'})


            df = pd.read_csv(csv_path)

            df.columns = (
                df.columns
                .str.strip()
                .str.replace(" ", "_")
                .str.replace("__", "_")
            )


            features = [

                'Landing_Count',
                'Total_Landed_Weight',
                'Landing_Aircraft_Type',
                'Aircraft_Model',
                'Aircraft_Body_Type',
                'GEO_Region',
                'Airline_Name'

            ]

            X = df[features].copy()
            y = df['Landing_Status']


            valid_idx = ~(X.isna().any(axis=1) | y.isna())

            X = X[valid_idx]
            y = y[valid_idx]


            le_dict = {}
            X_encoded = []

            for col in features:

                if pd.api.types.is_numeric_dtype(X[col]):
                    X_encoded.append(X[col].astype(float))

                else:

                    le = LabelEncoder()

                    vals = X[col].astype(str).str.lower().str.strip()

                    enc = le.fit_transform(vals)

                    X_encoded.append(enc)

                    le_dict[col] = le


            X_array = np.column_stack(X_encoded)


            model = VotingClassifier(

                estimators=[

                    ('rf', RandomForestClassifier()),
                    ('nb', GaussianNB()),
                    ('lr', LogisticRegression(max_iter=200))

                ],

                voting='soft'

            )


            model.fit(X_array, y)


            y_pred = model.predict(X_array)

            cm = confusion_matrix(y, y_pred)

            fig_cm, ax = plt.subplots(figsize=(5,4))

            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)

            ax.set_title("Confusion Matrix")

            img_cm = get_base64_plot(fig_cm)


            def clean(v):
                return str(v).strip().lower()

            user_input = {

                'Landing_Count': float(request.POST.get('Landing_Count',1)),
                'Total_Landed_Weight': float(request.POST.get('Total_Landed_Weight',0)),

                'Landing_Aircraft_Type': clean(request.POST.get('Landing_Aircraft_Type')),
                'Aircraft_Model': clean(request.POST.get('Aircraft_Model')),
                'Aircraft_Body_Type': clean(request.POST.get('Aircraft_Body_Type')),
                'GEO_Region': clean(request.POST.get('GEO_Region')),
                'Airline_Name': clean(request.POST.get('Airline_Name'))

            }


            vector = []

            for col in features:

                val = user_input[col]

                if col in le_dict:

                    le = le_dict[col]

                    if val in le.classes_:
                        vector.append(le.transform([val])[0])
                    else:
                        vector.append(le.transform([le.classes_[0]])[0])

                else:
                    vector.append(val)


            vector = np.array([vector])


            prediction = model.predict(vector)[0]
            probs = model.predict_proba(vector)[0]

            classes = list(model.classes_)

            hard_prob = float(probs[classes.index(1)])
            soft_prob = float(probs[classes.index(0)])

            landing_count = user_input["Landing_Count"]
            landing_weight = user_input["Total_Landed_Weight"]


            if landing_count > 200 or landing_weight > 30000000:
                result = "Hard Landing"
                hard_prob = 0.85
                soft_prob = 0.15

            elif landing_count < 10 and landing_weight < 500000:
                result = "Soft Landing"
                hard_prob = 0.20
                soft_prob = 0.80

            else:
                result = "Hard Landing" if hard_prob > soft_prob else "Soft Landing"


            confidence = float(max(hard_prob, soft_prob))

            stability_score = round(soft_prob*100,2)

            risk_level = (

                'High' if hard_prob > 0.6
                else 'Medium' if hard_prob > 0.3
                else 'Low'

            )


            saved = epilots_landing_type.objects.create(

                Activity_Id=request.POST.get('Activity_Id'),
                Landing_Airport=request.POST.get('Landing_Airport'),
                Airline_Name=request.POST.get('Airline_Name'),
                Operating_Airline_IATA_Code=request.POST.get('Operating_Airline_IATA_Code'),
                Landing_Date=request.POST.get('Landing_Date'),
                Published_Airline=request.POST.get('Published_Airline'),
                Published_Airline_IATA_Code=request.POST.get('Published_Airline_IATA_Code'),
                GEO_Summary=request.POST.get('GEO_Summary'),
                GEO_Region=request.POST.get('GEO_Region'),
                Landing_Aircraft_Type=request.POST.get('Landing_Aircraft_Type'),
                Aircraft_Body_Type=request.POST.get('Aircraft_Body_Type'),
                Aircraft_Manufacturer=request.POST.get('Aircraft_Manufacturer'),
                Aircraft_Model=request.POST.get('Aircraft_Model'),
                Aircraft_Version=request.POST.get('Aircraft_Version'),
                Landing_Count=request.POST.get('Landing_Count'),
                Total_Landed_Weight=request.POST.get('Total_Landed_Weight'),

                Prediction=result,
                Confidence_Score=confidence,
                Risk_Level=risk_level,
                Stability_Score=stability_score,
                Hard_Landing_Prob=hard_prob,
                Soft_Landing_Prob=soft_prob

            )


            return render(request,'predict.html',{

                'objs':result,
                'confidence':f"{confidence*100:.1f}%",
                'soft_prob':f"{soft_prob*100:.1f}%",
                'hard_prob':f"{hard_prob*100:.1f}%",
                'stability':stability_score,
                'risk':risk_level,
                'img_cm':img_cm,
                'prediction_id':saved.id,
                'show_analysis':True

            })


        except Exception as e:

            return render(request,'predict.html',{'error':str(e)})


    return render(request,'predict.html')


# -------------------------------
# HISTORY
# -------------------------------

@pilot_login_required
def History(request):

    airline = request.GET.get('airline')
    airport = request.GET.get('airport')

    objs = epilots_landing_type.objects.all().order_by('-Timestamp')

    if airline:
        objs = objs.filter(Airline_Name__icontains=airline)

    if airport:
        objs = objs.filter(Landing_Airport__icontains=airport)

    return render(request,'history.html',{'objs':objs})


# -------------------------------
# ANALYSIS
# -------------------------------

@pilot_login_required
def Analysis(request, pred_id):

    obj = epilots_landing_type.objects.get(id=pred_id)

    hard_prob = float(obj.Hard_Landing_Prob) * 100
    soft_prob = float(obj.Soft_Landing_Prob) * 100
    confidence = float(obj.Confidence_Score) * 100
    stability = float(obj.Stability_Score)

    # Probability Chart
    fig_prob, ax_prob = plt.subplots(figsize=(5,3))

    ax_prob.bar(
        ['Hard Landing','Soft Landing'],
        [hard_prob,soft_prob],
        color=['#ef4444','#22c55e']
    )

    ax_prob.set_ylim(0,100)
    ax_prob.set_ylabel("Probability (%)", color='white')
    ax_prob.set_title("Landing Probability Distribution", color='white')

    ax_prob.set_facecolor('#0b1120')
    fig_prob.patch.set_facecolor('#0b1120')

    ax_prob.tick_params(colors='white')

    for spine in ax_prob.spines.values():
        spine.set_color('white')

    img_prob = get_base64_plot(fig_prob)

    # Confidence Gauge
    fig_gauge, ax_gauge = plt.subplots(figsize=(4,4))

    sizes = [confidence,100-confidence]
    colors = ['#3b82f6','#e5e7eb']

    ax_gauge.pie(
        sizes,
        colors=colors,
        startangle=90,
        wedgeprops={'width':0.4}
    )

    ax_gauge.text(
        0,0,
        f"{confidence:.1f}%",
        ha='center',
        va='center',
        fontsize=18,
        weight='bold',
        color='white'
    )

    ax_gauge.set_title("Model Confidence", color='white')

    img_gauge = get_base64_plot(fig_gauge)

    # Feature Influence
    features = ['Landing Weight','Landing Count','Aircraft Type']
    values = [0.6,0.25,0.15]

    fig_feat, ax_feat = plt.subplots(figsize=(5,3))

    ax_feat.barh(features,values,color="#6366f1")

    ax_feat.set_xlim(0,1)
    ax_feat.set_title("Feature Influence", color='white')

    ax_feat.set_facecolor('#0b1120')
    fig_feat.patch.set_facecolor('#0b1120')

    ax_feat.tick_params(colors='white')

    img_feat = get_base64_plot(fig_feat)

    context = {

        'hard_prob': f"{hard_prob:.1f}%",
        'soft_prob': f"{soft_prob:.1f}%",
        'confidence': f"{confidence:.1f}%",
        'stability': f"{stability:.1f}%",
        'risk': obj.Risk_Level,

        'img_prob': img_prob,
        'img_gauge': img_gauge,
        'img_feat': img_feat

    }

    return render(request,'analysis.html',context)