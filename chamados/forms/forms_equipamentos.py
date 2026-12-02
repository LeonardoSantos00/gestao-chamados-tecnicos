
from django import forms

from chamados.models import Equipamento


class EquipamentoForm(forms.ModelForm):
    """
    Formulário responsável pelo cadastro e edição dos equipamentos.

    Utiliza o ModelForm para gerar os campos automaticamente
    a partir do Model Equipamento.
    """

    class Meta:
        # Define qual Model será utilizado pelo formulário.
        model = Equipamento

        # Define os campos que estarão disponíveis no formulário.
        fields = [
            'tipo',
            'marca',
            'modelo',
            'mac',
            'num_serie',
            'status',
            'cliente',
        ]

        # Personaliza os campos para utilização com Bootstrap.
        widgets = {
            'tipo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Roteador, ONU...',
            }),

            'marca': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: TP-Link, Huawei...',
            }),

            'modelo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o modelo do equipamento',
            }),

            'mac': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '00:1A:2B:3C:4D:5E',
            }),

            'num_serie': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Informe o número de série',
            }),

            'status': forms.Select(attrs={
                'class': 'form-select',
            }),

            'cliente': forms.Select(attrs={
                'class': 'form-select',
            }),
        }

    def clean(self):
        """
        Valida as regras de negócio relacionadas ao status
        e ao cliente associado ao equipamento.
        """

        # Executa as validações padrão do ModelForm.
        cleaned_data = super().clean()

        # Recupera os valores já validados pelo Django.
        status = cleaned_data.get('status')
        cliente = cleaned_data.get('cliente')

        # Equipamentos em estoque não podem estar associados
        # a um cliente, pois ainda não foram instalados.
        if status == 'ESTOQUE' and cliente:
            self.add_error(
                'cliente',
                'Um equipamento em estoque não pode estar associado a um cliente.'
            )

        # Equipamentos instalados obrigatoriamente precisam
        # estar associados a um cliente.
        elif status == 'INSTALADO' and not cliente:
            self.add_error(
                'cliente',
                'É necessário selecionar um cliente para equipamentos instalados.'
            )

        # Equipamentos em manutenção podem ou não possuir
        # um cliente associado. Nenhuma alteração é feita nesse caso.

        return cleaned_data