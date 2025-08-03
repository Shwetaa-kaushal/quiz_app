from flask import Flask,render_template,request,redirect,url_for,flash,session  # third party module
from user import UserOperation            # User defined module
from admin import AdminOperation          # User defined module
from encryption import encrypt            # User defined module
from validation import Validation         # User defined module
from myEmail import Email          # User defined module  
from datetime import date
import random

app = Flask(__name__)
app.secret_key='fhdctyfubgkyugyrdgds'

userObj = UserOperation() #create object of useroperation (user module)
validObj = Validation()   #create object of Validation class (validation module)
emailObj = Email(app)     #Email Object 
adminObj = AdminOperation()

otp={} #Empty dictionary for otp

#-----------------------------------------Routing of index.html page---------------------------------------
@app.route('/')
def index():
       return render_template('index.html')
#-----------------------------------------Routing of about.html page---------------------------------------
@app.route('/about')
def about():
       return render_template('about.html')

#-----------------------------------------Routing of userSignup.html ----------------------------------------
@app.route('/userSignup',methods=['GET','POST'])
def userSignup():
    if request.method=='GET':
       return render_template ('userSignup.html')
    else:
        firstName = request.form['firstName']
        lastName = request.form['lastName']
        email = request.form['email']
        mobile = request.form['mobile']
        password =request.form['password']

        #-------- empty validation --------
        fieldList = [firstName,lastName,email,mobile,password]
        status = validObj.checkEmpty(fieldList)
        if status:
            flash("Field cannot be empty !!!")
            return redirect(url_for('userSignup'))
        
        #--------- alpha validation ----------
        status = validObj.checkAlpha(firstName)
        if status:
            flash("Firstname must be character .. Try with no space..")
            return redirect(url_for('userSignup'))
       
        #--------- Mobile validation ---------
        status = validObj.checkMobile(mobile)
        if status :
            flash("Mobile must be of 10 digit")
            return redirect(url_for('userSignup'))
        
        # --------- encrypt password -----------
        password = encrypt(password)

        status = userObj.userInsert(firstName, lastName, email, mobile, password)
        if status:
            flash("Signup successful! You can now log in.")
            return redirect(url_for('userLogin'))
        else:
            flash("Signup failed! Email might already be registered.")
            return redirect(url_for('userSignup'))
#--------------------------------------Routing of contact.html ------------------------------------
@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method=='GET':
       return render_template ('contact.html')
    else:
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        today = date.today()

        #-------- empty validation --------
        fieldList = [name,email,message]
        status = validObj.checkEmpty(fieldList)
        if status:
            flash("Field cannot be empty !!!")
            return redirect(url_for('contact'))
        
        ao = AdminOperation()
        ao.insertContact(name, email, message, today)
        
        flash("Your feedback submitted successfully!! Thank You for your feedback!")
        return redirect(url_for('contact'))
#--------------------------------------Routing of userLogin.html ------------------------------------
@app.route('/userLogin',methods=['GET','POST'])
def userLogin():
     if request.method=='GET':
       return render_template ('userLogin.html')
     else:
         email = request.form['email']
         password = request.form['password']
           #-------- empty validation --------
         fieldList = [email,password]
         status = validObj.checkEmpty(fieldList)
         if status:
            flash("Field cannot be empty !!!")
            return redirect(url_for('userLogin'))
         # --------- encrypt password -----------
         password = encrypt(password)
         # -----------check user login ---------
         status = userObj.userLogin(email,password)
         if status:
             return redirect(url_for('userDash'))
         else:
             flash('Invalid email or password!!!')
             return redirect(url_for('userLogin'))

 
#--------------------------------------Routing of userLogout.html ------------------------------------    
@app.route('/userLogout')
def userLogout():
    session.clear()
    flash("Logged out successfully !!!")
    return redirect(url_for('userLogin'))


#--------------------------------------Routing of userDash.html ------------------------------------
@app.route('/userDash')
def userDash():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userDash.html')
        
    else:
        flash("Please login to access this page !!")
        return redirect('userLogin')    


#--------------------------------------Routing of userProfile.html ------------------------------------
@app.route('/userProfile',methods=['GET','POST'])
def userProfile():
    if 'userEmail' in session:
        
        if request.method=='GET':
            data = userObj.userProfile()
            return render_template('userProfile.html',record=data)
        else:
            firstName = request.form['firstName']
            lastName = request.form['lastName']
            mobile = request.form['mobile']
            
            #-------- empty validation --------
            fieldList = [firstName,lastName,mobile]
            status = validObj.checkEmpty(fieldList)
            if status:
                flash("Field cannot be empty !!!")
                return redirect(url_for('userProfile'))
            
            #--------- alpha validation ----------
            status = validObj.checkAlpha(firstName)
            if status:
                flash("Firstname must be character .. Try with no space..")
                return redirect(url_for('userSignup'))
        
            #---------- Mobile validation ---------
            status = validObj.checkMobile(mobile)
            if status :
                flash("Mobile must be of 10 digit")
                return redirect(url_for('userProfile'))
            
            userObj.userUpdate(firstName,lastName,mobile)
            flash("Your profile is updated successfully !!!")
            return redirect(url_for('userProfile'))

    else:
        flash("Please login to access this page !!")
        return redirect('userLogin')     


#--------------------------------------Routing of delete Account ------------------------------------  
@app.route('/userDelete',methods=['GET','POST'])
def userDelete():
    if 'userEmail' in session:
        if request.method=='GET':
            userObj.userDelete(session['userEmail'])
            flash("Your account is deleted successfully.. Hope see you soon !!")
            return redirect('userSignup')
        
    else:
        flash("Please login to access this page !!")
        return redirect('userLogin')   

#--------------------------------------Routing of userPassword.html ------------------------------------   
@app.route('/userPassword',methods=['GET','POST'])
def userPassword():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userPassword.html')
        else:
            oldPassword = request.form['oldPassword']
            newPassword = request.form['newPassword']
            oldPassword = encrypt(oldPassword)
            newPassword = encrypt(newPassword)
            status=userObj.userPassword(oldPassword,newPassword)
            if status:
                session.clear()
                flash("Your password is updated successfully !! Login Again..")
                return redirect(url_for('userLogin'))
            else:
                flash("Your old password is invalid !!")
                return redirect(url_for('userPassword'))
        
    else:
        flash("Please login to access this page !!")
        return redirect('userLogin') 

#--------------------------------------Routing of userPlayQuiz.html ------------------------------------   

@app.route('/userPlayQuiz',methods=['GET','POST'])
def userPlayQuiz():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userPlayQuiz.html')
        else:
          level = request.form['level']
          quiz = userObj.userQuizQues(level)
          return render_template('userPlayQuiz.html',record=quiz,level=level)
    else:
        flash("Please login to access this page !!")
        return redirect(url_for('userLogin'))
      
@app.route('/userAnsCheck',methods=['GET','POST'])
def userAnsCheck():
    if 'userEmail' in session:
        if request.method=='POST':
            level = request.args.get('level')
            ans = request.form           # dictionary
            score = userObj.userAnsCheck(ans)
            userObj.scorecardInsert(level,score)
            return redirect(url_for('userScoreBoard',level=level))
    else:
        flash("Please login to access this page !!")
        return redirect(url_for('userLogin'))
    
# ------------------------------------------Routing of userScoreBoard.html----------------------------------

@app.route('/userScoreBoard',methods=['GET','POST'])
def userScoreBoard():
    if 'userEmail' in session:
        if request.method=='GET':
            level = request.args.get('level')
            score = userObj.userScore(level)
            topRank = userObj.userTopRank(level)
            total = userObj.userTotal(level)
            # return topRank
            return render_template('userScoreBoard.html',score=score,topRank=topRank,level=level,total=total)
    else:
        flash("Please login to access this page !!")
        return redirect(url_for('userLogin'))
       
# ---------------------------------------------------------------------------------------------------------
# ------------------------------------------------ Admin --------------------------------------------------
# ---------------------------------------------------------------------------------------------------------         return render_t
    
# --------------------------------------Routing of adminLogin.html-------------------------------------------------
    
@app.route('/adminLogin',methods=["POST","GET"])
def adminLogin():
    if request.method == 'GET':
        return render_template('adminLogin.html')
    else:
        user = request.form['user']
        password = request.form['password']
        status=adminObj.adminLogin(user,password)
        if status:
            return redirect(url_for('adminDash'))
        else:
            flash("invalid user or password!!!")
            return redirect(url_for('adminLogin'))

@app.route('/adminLogout')
def adminLogout():
    session.clear()
    flash("logged out successfully!!!")
    return redirect(url_for('adminLogin'))

# ---------------------------------------Routing of adminDash.html---------------------------------------------
@app.route('/adminDash',methods=['GET','POST'])
def adminDash():
    if 'admin' in session:
        if request.method=='GET':
            return render_template('adminDash.html') 
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))

# ---------------------------------------Routing of quizForm.html---------------------------------------------

@app.route('/quizForm',methods=['POST','GET'])
def quizForm():
    if 'admin' in session:
        if request.method == 'GET':
            return render_template('quizForm.html')
        else:
            level = request.form['level']
            ques = request.form['ques']
            opt1 = request.form['opt1']
            opt2 = request.form['opt2']
            answer = request.form['answer']

            adminObj.quizInsert(level,ques,opt1,opt2,answer)
            flash("Question is Added Successfully!!")
            return redirect(url_for('quizForm'))
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))
    
# ---------------------------------------Routing of quizView.html---------------------------------------------

@app.route('/quizView',methods=['GET','POST'])
def quizView():
    if 'admin' in session:
        if request.method=='GET':
            record = adminObj.quizView()
            return render_template('quizView.html',record=record)
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))

@app.route('/quizDelete',methods=['GET','POST'])
def quizDelete():
    if 'admin' in session:
        if request.method=='GET':
            quesID = request.args.get('quesID')
            adminObj.quizDelete(quesID)
            flash("Question is deleted successfully!!!")
            return redirect(url_for('quizView'))
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin')) 

# ---------------------------------------Routing of userRecord.html---------------------------------------------
   
@app.route('/userRecord',methods=['GET','POST'])
def userRecord():
    if 'admin' in session:
        if request.method=='GET':
            record = adminObj.userRecord()
            return render_template('userRecord.html',record=record)
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin')) 



# -----------------------------------Routing of adminFeedback.html----------------------------------
@app.route('/adminFeedback')
def adminFeedback():
    if 'admin' in session:
        adminObj = AdminOperation()
        contact_data = adminObj.fetchContacts()
        return render_template('adminFeedback.html', contacts=contact_data)
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))


# @app.route('/greeting/<name>')                        
# def greeting(name):
#     return f"good morning {name}"


if __name__ =='__main__':
    app.run(port= 5001,debug=True)  #server activate 