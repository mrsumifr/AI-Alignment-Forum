from flask import Flask, render_template, redirect, url_for, request, session, flash
import firebase_admin
from firebase_admin import credentials, auth, firestore, storage
from flask import Flask, render_template
from flask_login import login_required
import os
import uuid
from datetime import datetime
import requests
from flask import Flask, send_from_directory


app = Flask(__name__)
app.secret_key = os.urandom(24)


cred = credentials.Certificate("firebase-adminsdk.json")
firebase_admin.initialize_app(cred, {
    'storageBucket': 'abmsstudies.appspot.com'
})

db = firestore.client()

bucket = storage.bucket()

NEWS_API_KEY = "4ee6df500899324308d1f2ba2ae2a5bb"



@app.route('/')
def index():
    if session.get('logged_in'):
        return redirect(url_for('dashboard'))
    return render_template('front page.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            user = auth.create_user(email=email, password=password, display_name=name)

            flash("🎉 User signed up successfully! Please log in.", "success")
            return redirect(url_for('login'))  
        except Exception as e:
            flash(f"❌ Error: {str(e)}", "error")
            return redirect(url_for('signup'))

    return render_template('signup.html')

@app.route('/login333', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email:
            flash("❌ Email is missing. Please try again.", "error")
            return redirect(url_for('login'))

        try:
            user = auth.get_user_by_email(email)

            session['logged_in'] = True
            session['username'] = email
            flash("🎉 You are successfully logged in!", "success")
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash("❌ Invalid email or password", "error")
            return redirect(url_for('login'))
    
    return render_template('login333.html') 



@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('index'))
    return render_template('style_dashboard.html',search_type='dashboard') 

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))

@app.route('/PROCEDURE')
def procedure():
    return render_template('PROCEDURE.html') 

@app.route('/books/<filename>')
def serve_book(filename):
    return send_from_directory('books', filename)

@app.route('/images/<filename>')
def serve_book_thumbnail(filename):
    return send_from_directory('images', filename)

@app.route('/components/Contact', methods=['GET', 'POST'])
def contact():
    """
    Handle contact form submission and store in Firestore.
    """
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        if not all([name, email, message]):
            flash("All fields are required!", "error")
            return render_template('components/Contact.html')

        try:
            contact_data = {
                'name': name.strip(),
                'email': email.strip(),
                'message': message.strip(),
                'timestamp': firestore.SERVER_TIMESTAMP,
                'status': 'pending'
            }

            db.collection('contacts').add(contact_data)
            
            flash("Message sent successfully! We'll get back to you soon.", "success")
            return redirect(url_for('contact'))
            
        except Exception as e:
            flash(f"Error sending message: {str(e)}", "error")
            return render_template('components/Contact.html')

    return render_template('components/Contact.html',search_type='contact')

@app.route('/components/Resources', methods=['GET', 'POST'])
def resources():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    posts_list = []
    search_query = None
    
    if request.method == 'POST':
        search_query = request.form.get('searchQuery', '').strip()
        if search_query:
            posts = db.collection('posts').stream()
            posts_list = [
                {'id': post.id, **post.to_dict()}
                for post in posts
                if (search_query.lower() in post.to_dict().get('title', '').lower() or 
                    search_query.lower() in post.to_dict().get('content', '').lower())
            ]
        else:
            posts = db.collection('posts').order_by('timestamp', direction=firestore.Query.DESCENDING).stream()
            posts_list = [{'id': post.id, **post.to_dict()} for post in posts]
    else:
        posts = db.collection('posts').order_by('timestamp', direction=firestore.Query.DESCENDING).stream()
        posts_list = [{'id': post.id, **post.to_dict()} for post in posts]
    
    return render_template(
        'components/Resources.html', 
        posts=posts_list, 
        search_type='resources',
        search_query=search_query,
        current_user=session.get('username') 
    )


@app.route('/components/Events')
def events():
    API_URL = f"https://gnews.io/api/v4/top-headlines?category=world&lang=en&country=us&max=5&apikey={NEWS_API_KEY}"
    
    try:
        response = requests.get(API_URL)
        news_data = response.json()
        articles = news_data.get("articles", [])
    except Exception as e:
        print(f"Error fetching news: {e}")
        articles = []

    return render_template("/components/Events.html", articles=articles,search_type='events')

@app.route('/components/Library')
def library():
    return render_template('/components/Library.html',search_type='library')

@app.route('/components/Questions')
def questions():
    return render_template('/components/Questions.html',search_type='questions')

@app.route('/components/Posts')
def posts():
    return render_template('/components/Posts.html')

@app.route('/components/About')
def about():
    return render_template('/components/About.html')

@app.route('/components/Blog')
def blog():
    return render_template('/components/Blog.html')

@app.route('/forum')
def forum():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    posts = db.collection('posts').order_by('timestamp', direction=firestore.Query.DESCENDING).stream()
    posts_list = [{'id': post.id, **post.to_dict()} for post in posts]
    return render_template('forum.html', posts=posts_list, current_user=session.get('username'))

@app.route('/forum/post/<post_id>/delete', methods=['POST'])
def delete_post(post_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    try:
        post_ref = db.collection('posts').document(post_id)
        post = post_ref.get()
        
        if not post.exists:
            flash("Post not found", "error")
            return redirect(url_for('resources'))
            
        post_data = post.to_dict()
        if post_data['author'] != session.get('username'):
            flash("You can only delete your own posts", "error")
            return redirect(url_for('resources'))
            
       
        post_ref.delete()
        
       
        if 'media' in post_data:
            try:
                blob = bucket.blob(post_data['media'].split('/')[-1])
                blob.delete()
            except:
                pass 
                
        flash("Post deleted successfully", "success")
    except Exception as e:
        flash(f"Error deleting post: {str(e)}", "error")
        
    return redirect(url_for('resources'))

@app.route('/forum/post', methods=['GET', 'POST'])
def create_post():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    title = request.form.get('title', '')
    content = request.form.get('content', '')

    if request.method == 'POST':
        media = request.files.get('media')
        post_data = {
            'title': title,
            'content': content,
            'author': session.get('username'),
            'timestamp': firestore.SERVER_TIMESTAMP,
            'comments': []
        }

        media_url = None
        if media:
            try:
                random_str = uuid.uuid4().hex
                filename = f"posts/{random_str}_{os.path.basename(media.filename)}"

                blob = bucket.blob(filename)
                blob.upload_from_file(media)
                blob.make_public()

                media_url = blob.public_url
                post_data['media'] = media_url
            except Exception as e:
                flash(f"Error uploading media: {str(e)}", "error")
                return render_template('create_post.html', title=title, content=content)

        try:
            db.collection('posts').add(post_data)
            flash("Post created successfully!", "success")
            return redirect('/components/Resources')
        except Exception as e:
            flash(f"Error creating post: {str(e)}", "error")
            return render_template('create_post.html', title=title, content=content)

    return render_template('create_post.html', title=title, content=content,search_type='create-post')



@app.route('/forum/post/<post_id>', methods=['GET', 'POST'])
def view_post(post_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    post = db.collection('posts').document(post_id).get()
    if not post.exists:
        flash("Post not found", "error")
        return redirect(url_for('forum'))
    post_data = {'id': post.id, **post.to_dict()}
    if request.method == 'POST':
        comment = request.form.get('comment')
        try:
            new_comment = {
                'content': comment,
                'author': session['username']
            }
            db.collection('posts').document(post_id).update({
                'comments': firestore.ArrayUnion([new_comment])
            })
        
            flash("Comment added!", "success")
            return redirect(url_for('view_post', post_id=post_id))
        except Exception as e:
            flash(f"Error adding comment: {str(e)}", "error")
            return redirect(url_for('view_post', post_id=post_id))
    return render_template('view_post.html', post=post_data,search_type='view-post')


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
    
    
   
