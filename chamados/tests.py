
from decimal import Decimal

from django.test import TestCase

from chamados.forms.forms_equipamentos import EquipamentoForm
from chamados.models import Cliente, Plano


class EquipamentoFormTests(TestCase):
    """
    Testa as regras de validação do formulário de equipamentos.

    Cada teste verifica se a combinação entre status e cliente
    está de acordo com as regras de negócio do sistema.
    """

    def setUp(self):
        """
        Prepara os registros necessários para os testes.

        O Django executa este método antes de cada teste,
        criando os dados no banco de testes temporário.
        """

        # Cria um plano para atender à obrigatoriedade
        # do relacionamento entre Cliente e Plano.
        self.plano = Plano.objects.create(
            nome='Plano de Teste',
            velocidade_download=500,
            velocidade_upload=250,
            preco_mensal=Decimal('99.90'),
            ativo=True,
        )

        # Cria um cliente que poderá ser associado
        # aos equipamentos durante os testes.
        self.cliente = Cliente.objects.create(
            nome='Cliente de Teste',
            cpf='123.456.789-00',
            email='cliente.teste@example.com',
            telefone='77999999999',
            endereco='Rua de Teste, 100',
            bairro='Centro',
            cidade='Guanambi',
            plano=self.plano,
        )

    def dados_equipamento(self, status, cliente=None):
        """
        Monta os dados enviados ao formulário.

        Quando nenhum cliente é informado, envia uma string vazia,
        representando a ausência de seleção no campo do formulário.
        """

        return {
            'tipo': 'Roteador',
            'marca': 'TP-Link',
            'modelo': 'Archer C6',
            'mac': '00:1A:2B:3C:4D:5E',
            'num_serie': 'SERIE-TESTE-001',
            'status': status,
            'cliente': str(cliente.pk) if cliente else '',
        }

    def test_estoque_sem_cliente(self):
        """Equipamento em estoque sem cliente deve ser válido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('ESTOQUE')
        )

        self.assertTrue(form.is_valid())

    def test_estoque_com_cliente(self):
        """Equipamento em estoque com cliente deve ser inválido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('ESTOQUE', self.cliente)
        )

        self.assertFalse(form.is_valid())
        self.assertIn('cliente', form.errors)

    def test_instalado_com_cliente(self):
        """Equipamento instalado com cliente deve ser válido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('INSTALADO', self.cliente)
        )

        self.assertTrue(form.is_valid())

    def test_instalado_sem_cliente(self):
        """Equipamento instalado sem cliente deve ser inválido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('INSTALADO')
        )

        self.assertFalse(form.is_valid())
        self.assertIn('cliente', form.errors)

    def test_manutencao_sem_cliente(self):
        """Equipamento em manutenção sem cliente deve ser válido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('MANUTENCAO')
        )

        self.assertTrue(form.is_valid())

    def test_manutencao_com_cliente(self):
        """Equipamento em manutenção com cliente deve ser válido."""

        form = EquipamentoForm(
            data=self.dados_equipamento('MANUTENCAO', self.cliente)
        )

        self.assertTrue(form.is_valid())
