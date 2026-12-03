from django import forms

from core.validadores import cnpj_valido, cpf_valido, somente_digitos, validar_telefone

from .models import Cliente


class ClienteForm(forms.ModelForm):
    """Formulário de cadastro e edição de clientes."""

    # O campo é redefinido aqui para aceitar o documento digitado com
    # pontuação (até 18 caracteres). A limpeza acontece em clean_documento.
    documento = forms.CharField(
        label='CPF ou CNPJ',
        max_length=18,
        help_text='Pode digitar com ou sem pontuação.',
        widget=forms.TextInput(attrs={'placeholder': '000.000.000-00'}),
        error_messages={'unique': 'Já existe um cliente com este CPF ou CNPJ.'},
    )

    class Meta:
        model = Cliente
        fields = ['nome', 'documento', 'telefone', 'email', 'endereco']
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome ou razão social'}),
            'telefone': forms.TextInput(attrs={'placeholder': '(00) 00000-0000'}),
            'email': forms.EmailInput(attrs={'placeholder': 'contato@exemplo.com'}),
            'endereco': forms.TextInput(attrs={'placeholder': 'Rua, número e bairro'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Na edição, mostra o documento já com pontuação.
        if self.instance.pk:
            self.initial['documento'] = self.instance.documento_formatado

    def clean_nome(self):
        return self.cleaned_data['nome'].strip()

    def clean_documento(self):
        # Mantém apenas os números: "123.456.789-09" vira "12345678909".
        documento = somente_digitos(self.cleaned_data['documento'])
        if len(documento) == 11:
            if not cpf_valido(documento):
                raise forms.ValidationError('CPF inválido. Confira os números digitados.')
        elif len(documento) == 14:
            if not cnpj_valido(documento):
                raise forms.ValidationError('CNPJ inválido. Confira os números digitados.')
        else:
            raise forms.ValidationError(
                'Informe um CPF com 11 dígitos ou um CNPJ com 14 dígitos.'
            )
        return documento

    def clean_telefone(self):
        # "31999990001" vira "(31) 99999-0001"; número sem DDD é recusado.
        return validar_telefone(self.cleaned_data['telefone'])
