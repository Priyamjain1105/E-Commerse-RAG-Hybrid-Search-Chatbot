from web_interface.app import db

class Club1(db.Model):
      __tablename__ = 'club1'
      sno = db.Column(db.Integer,primary_key = True)
      name = db.Column(db.String(80))
      email = db.Column(db.String(80))
      password = db.Column(db.String(80))

def to_dict(self):
      return{
            "sno":self.sno,
            "name":self.name,
            "email":self.email,
            "password":self.password
      }

class Service(db.Model):
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendors.id"))
    service_name = db.Column(db.String(150), nullable=False)
    service_type = db.Column(db.String(150), nullable=False)
    duration_minutes = db.Column(db.Integer)
    service_cost = db.Column(db.Integer)
    
    