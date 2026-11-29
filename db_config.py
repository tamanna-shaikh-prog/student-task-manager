import mysql.connector

# function for Database connection
def get_database_connection():

        # Database connection Details 
        connection = mysql.connector.connect(

             host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
             user = "4HME1pMxQ5feJ2w.root",
             password ="iUOM8hMs3o9mGKMu",
             database = "student_task_manager",
             port = 4000

        )
        return connection