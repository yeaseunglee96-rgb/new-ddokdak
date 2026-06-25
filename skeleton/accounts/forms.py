from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

class CustomUserCreationForm(UserCreationForm):
    # 관심 종목을 다중 선택으로 받기 위한 설정 (명세서 예시 참고)
    INTEREST_CHOICES = [
        ('KOSPI 주식', 'KOSPI 주식'),
        ('KOSDAQ 주식', 'KOSDAQ 주식'),
        ('금', '금'),
        ('미국 주식 (S&P 500)', '미국 주식 (S&P 500)'),
        ('국채', '국채'),
        ('외환/환율', '외환/환율'),
    ]
    interest_stocks = forms.MultipleChoiceField(
        choices=INTEREST_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='관심 종목'
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = UserCreationForm.Meta.fields + ('nickname', 'profile_image', 'interest_stocks')

    def save(self, commit=True):
        user = super().save(commit=False)
        # 리스트 형태의 관심 종목을 콤마로 구분된 문자열로 저장
        user.interest_stocks = ",".join(self.cleaned_data.get('interest_stocks', []))
        if commit:
            user.save()
        return user

class CustomUserChangeForm(UserChangeForm):
    # 비밀번호 변경은 별도의 뷰에서 처리하므로 여기선 제외 가능
    password = None

    class Meta:
        model = get_user_model()
        fields = ('nickname', 'profile_image', 'interest_stocks')
