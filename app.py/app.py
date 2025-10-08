from flask import Flask, render_template
import tweepy
from textblob import TextBlob
import re


app = Flask(__name__)

consumer_key = "ZW0zyM3hrD8tdYnCho15AiYG8"
consumer_secret = "EUdJIjuklFDNAQtxVSAQLUXvThEmCoz821KTjOntPyNOveeUM5"
access_token = "1736097403042693120-7KB6foeTMj45hlMSxHzv0qpXzks8FZ"
access_token_secret = "lsug5IMBmIq6IN6JWBoagU4qF0tdZweUhiWh1JFSOCHA8"



def clean_tweet(tweet):
    """Remove links, mentions, and special characters from a tweet."""
    return ' '.join(
        re.sub("(@[A-Za-z0-9_]+)|([^0-9A-Za-z \t])|(\w+:\/\/\S+)", " ", tweet).split()
    )


def get_tweet_sentiment(tweet):
    """Return 'positive', 'neutral', or 'negative' based on sentiment polarity."""
    analysis = TextBlob(tweet)
    if analysis.sentiment.polarity > 0:
        return 'positive'
    elif analysis.sentiment.polarity == 0:
        return 'neutral'
    else:
        return 'negative'


def analyze_twitter_sentiment(query, num_tweets=100):
    """
    Fetch tweets for a given query and analyze sentiment.
    Returns summary data for the dashboard.
    """
    
    auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
    auth.set_access_token(access_token, access_token_secret)
    api = tweepy.API(auth, wait_on_rate_limit=True)

    positive, negative, neutral = 0, 0, 0

    try:
        
        tweets = api.search_tweets(q=query, count=num_tweets, lang="en")
        total = len(tweets)

        for tweet in tweets:
            cleaned_text = clean_tweet(tweet.text)
            sentiment = get_tweet_sentiment(cleaned_text)

            if sentiment == 'positive':
                positive += 1
            elif sentiment == 'negative':
                negative += 1
            else:
                neutral += 1

        
        if total > 0:
            pos_percent = (positive / total) * 100
            neg_percent = (negative / total) * 100
            neu_percent = (neutral / total) * 100
        else:
            pos_percent = neg_percent = neu_percent = 0

        return {
            "keyword": query,
            "total": total,
            "positive": positive,
            "negative": negative,
            "neutral": neutral,
            "positive_pct": pos_percent,
            "negative_pct": neg_percent,
            "neutral_pct": neu_percent
        }

    except tweepy.TweepyException as e:
        print(f"Error fetching tweets for {query}: {e}")
        return None



@app.route("/")
def index():
  
    nike_data = analyze_twitter_sentiment("Nike", num_tweets=100)
    adidas_data = analyze_twitter_sentiment("Adidas", num_tweets=100)

    return render_template("index.html", nike=nike_data, adidas=adidas_data)

if __name__ == "__main__":
    app.run(debug=True)
