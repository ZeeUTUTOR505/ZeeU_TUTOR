from utils.common import EmailServiceUtil


class EmailService:

    @staticmethod
    def send_register(name, grade, phone):
        return EmailServiceUtil.send_email(name, grade, phone)

    @staticmethod
    def send_exam(**kwargs):
        return EmailServiceUtil.send_exam_result_email(**kwargs)
