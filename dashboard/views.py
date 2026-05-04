from django.views.generic import TemplateView
from django.shortcuts import redirect, render
from django.http import HttpRequest, HttpResponse
from joblib import load
from django.http import JsonResponse
import re
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer
import nltk
nltk.download('punkt')
nltk.download('stopwords')

class DashboardListView(TemplateView):   
    template_name = 'dashboard/dashboard.html'


# Function to clean text
def cleanText(message):
    stop = stopwords.words('english')
    ss = SnowballStemmer("english")
    message = re.sub('[^a-zA-Z]', ' ', message)
    message = message.lower().split()
    return " ".join([ss.stem(word) for word in message if word not in stop])


def predict(request: HttpRequest) -> HttpResponse:
    try:
        # Load the vectorizer using joblib's load function
        vectorizer = load('count_vectorizer.pkl')  
    except Exception as e:
        # Handling error and providing feedback in case of failure
        return HttpResponse(f"An error occurred while loading the vectorizer: {e}", status=500)

    try:
        # Load your model similarly using joblib
        model = load('spamm_detection_model.pkl')  
    except Exception as e:
        return HttpResponse(f"An error occurred while loading the model: {e}", status=500)
    
    if request.method == 'POST':
        message = request.POST.get('message', '')
         
        # Clean and transform the input message
        cleaned_message = cleanText(message) 
        transformed_data = vectorizer.transform([cleaned_message])

        # Make a prediction with the loaded model
        prediction = model.predict(transformed_data)

        # Prepare the prediction result to be displayed
        prediction_result = 'spam' if prediction[0] == 1 else 'ham'
        
        return render(request, 'dashboard/result.html', {'prediction': prediction_result})
    
    else:
        # Redirect to the dashboard page if not a POST request
        return redirect('dashboard')
