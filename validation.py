class Validation:
    def checkEmpty(self,fieldList):
        for f in fieldList:
            if f =='':
                return True
        return False
    
    def checkMobile(self,data):
        if len(data)!=10 or not data.isdigit():
            return True
        return False
    
    def checkAlpha(self,data):
        if not data.isalpha():
            return True
        return False