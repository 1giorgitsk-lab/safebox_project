from rest_framework import serializers
from .models import CustomUser, SecretNote
import re


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    recovery_answer = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone_number', 'password', 'recovery_question', 'recovery_answer']

    def validate_password(self, value):
        # პაროლის სირთულის ვალიდაცია
        if not re.search(r'[A-Z]', value):
            raise serializers.ValidationError("პაროლი უნდა შეიცავდეს მინიმუმ ერთ დიდ ასოს (A-Z).")
        if not re.search(r'[0-9]', value):
            raise serializers.ValidationError("პაროლი უნდა შეიცავდეს მინიმუმ ერთ ციფრს (0-9).")
        return value

    def validate(self, data):
        # მოთხოვნა: მინიმუმ ერთი საკონტაქტო უნდა იყოს შევსებული (აქ რეგისტრაციისას მეილი სავალდებულოა)
        if not data.get('email') and not data.get('phone_number'):
            raise serializers.ValidationError("რეგისტრაციისთვის საჭიროა ელფოსტა ან ტელეფონის ნომერი.")
        return data

    def create(self, validated_data):
        """ვოვერრაიდებთ create მეთოდს, რათა პაროლი და აღდგენის კითხვა სწორად დაჰეშდეს"""
        recovery_answer = validated_data.pop('recovery_answer')
        password = validated_data.pop('password')

        # ვქმნით იუზერს
        user = CustomUser(**validated_data)
        user.set_password(password)  # ჰეშირებული პაროლი
        user.set_recovery_answer(recovery_answer)  # ჰეშირებული პასუხი

        # ავტომატურად სიმულაციას ვუკეთებთ ვერიფიკაციას (დავალების მოთხოვნით)
        user.is_email_verified = True
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """User-ის დეტალების და განახლების (Update/Delete) სერიალიზატორი"""

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'phone_number', 'is_email_verified', 'recovery_question']
        read_only_fields = ['id', 'email', 'is_email_verified']

    def update(self, instance, validated_data):
        """CRUD - Update მოდიფიკაცია"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PasswordRecoverySerializer(serializers.Serializer):
    """ექაუნთის აღდგენის სერიალიზატორი კითხვის საშუალებით"""
    email = serializers.EmailField()
    recovery_answer = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

    def validate(self, data):
        try:
            user = CustomUser.objects.get(email=data['email'])
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError("მომხმარებელი ამ მაილით ვერ მოიძებნა.")

        if not user.check_recovery_answer(data['recovery_answer']):
            raise serializers.ValidationError("უსაფრთხოების კითხვის პასუხი არასწორია.")

        data['user'] = user
        return data