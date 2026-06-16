from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class CustomUser(AbstractUser):
    # ელფოსტა ხდება უნიკალური საიდენტიფიკაციო ველი (Username-ის ნაცვლად)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, unique=True, blank=True, null=True)

    # ვერიფიკაციის სტატუსები
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)

    # Account Recovery ლოგიკა
    RECOVERY_QUESTIONS = [
        ('pet', 'რა ჰქვია თქვენს პირველ შინაურ ცხოველს?'),
        ('school', 'რა ერქვა თქვენს პირველ სკოლას?'),
        ('city', 'რომელ ქალაქში დაიბადეთ?'),
    ]
    recovery_question = models.CharField(max_length=50, choices=RECOVERY_QUESTIONS, blank=True, null=True)
    recovery_answer_hash = models.CharField(max_length=128, blank=True, null=True)

    # ავტორიზაციისთვის ვიყენებთ Email-ს Username-ის ნაცვლად
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def set_recovery_answer(self, raw_answer):
        """ინახავს უსაფრთხოების კითხვის პასუხს ჰეშირებულად (ისე, როგორც პაროლს)"""
        self.recovery_answer_hash = make_password(raw_answer.strip().lower())

    def check_recovery_answer(self, raw_answer):
        """ამოწმებს პასუხის სისწორეს"""
        return check_password(raw_answer.strip().lower(), self.recovery_answer_hash)

    def __str__(self):
        return self.email


class SecretNote(models.Model):
    """ლოგიკური ბიზნეს მოდელი: მომხმარებლის პირადი დაშიფრული ჩანაწერები"""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=255)
    content = models.TextField()  # რეალურ პროექტში აქ დაშიფრული ტექსტი ინახება
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.title}"