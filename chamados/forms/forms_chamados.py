from django import forms
from chamados.models import Chamado, Tecnico


class ChamadoForm (forms.ModelForm):
    class Meta:
        model = Chamado
        fields = [
            'cliente',
            'equipamento',
            'tipo_problema',
            'prioridade',
            'status',
            'descricao',
            'tecnicos',
        ]
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select',}),
            'equipamento': forms.Select(attrs={'class': 'form-select',}),
            'tipo_problema': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Sem sinal, trocar de Roteador...',}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Descreva o problema relatado pelo cliente...',}),
            'tecnicos': forms.SelectMultiple(attrs={'class': 'form-select',})
        }

        labels = {
            'cliente': 'Cliente',
            'equipamento': 'Equipamento (Opcional)',
            'tipo_problema': 'Tipo de Problema',
            'prioridade': 'Prioridade',
            'status': 'Status',
            'descricao': 'Descrição do Problema',
            'tecnicos':'Técnicos Responsáveis',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['prioridade'].widget.attrs['class'] = 'form-select'
        self.fields['status'].widget.attrs['class'] = 'form-select'
        self.fields['cliente'].empty_label = 'Selecione um cliente...'
        self.fields['equipamento'].empty_label = 'Nenhum equipamento vinculado'
        self.fields['tecnicos'].queryset = Tecnico.objects.filter(ativo=True)
