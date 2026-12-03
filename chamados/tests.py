
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from chamados.forms.forms_equipamentos import EquipamentoForm
from chamados.models import Chamado, Cliente, Equipamento, Plano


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


class EquipamentoViewTests(TestCase):
    """
    Testa o funcionamento das views de equipamentos.

    Verifica se as páginas de edição e exclusão respondem
    corretamente às requisições dos usuários.
    """

    def setUp(self):
        """
        Prepara os registros necessários para os testes das views.
        """

        # Cria um plano para atender ao relacionamento obrigatório do cliente.
        self.plano = Plano.objects.create(
            nome='Plano de Teste',
            velocidade_download=500,
            velocidade_upload=250,
            preco_mensal=Decimal('99.90'),
            ativo=True,
        )

        # Cria um cliente para os testes de relacionamento.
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

        # Cria um equipamento que será utilizado nos testes.
        self.equipamento = Equipamento.objects.create(
            tipo='Roteador',
            marca='TP-Link',
            modelo='Archer C6',
            mac='00:1A:2B:3C:4D:5E',
            num_serie='SERIE-VIEW-001',
            status='ESTOQUE',
        )

    def test_acessar_edicao_equipamento(self):
        """
        Verifica se a página de edição abre corretamente
        e apresenta os dados do equipamento existente.
        """

        # Obtém a URL de edição utilizando o nome registrado no urls.py.
        url = reverse(
            'chamados:equipamento_update',
            args=[self.equipamento.pk]
        )

        # Simula uma requisição GET para acessar a página.
        response = self.client.get(url)

        # Verifica se a página foi carregada com sucesso.
        self.assertEqual(response.status_code, 200)

        # Verifica se o formulário está associado ao equipamento correto.
        self.assertEqual(
            response.context['form'].instance.pk,
            self.equipamento.pk
        )

        # Verifica se os dados atuais do equipamento aparecem na página.
        self.assertContains(response, 'Archer C6')

    def test_editar_equipamento(self):
        """
        Verifica se os dados de um equipamento são atualizados
        corretamente após o envio do formulário.
        """

        # Obtém a URL de edição do equipamento.
        url = reverse(
            'chamados:equipamento_update',
            args=[self.equipamento.pk]
        )

        # Prepara os novos dados que serão enviados ao formulário.
        dados = {
            'tipo': 'Roteador',
            'marca': 'Intelbras',
            'modelo': 'Action RG 1200',
            'mac': '00:1A:2B:3C:4D:5E',
            'num_serie': 'SERIE-VIEW-001',
            'status': 'ESTOQUE',
            'cliente': '',
        }

        # Simula o envio dos dados através de uma requisição POST.
        response = self.client.post(url, dados)

        # Verifica se o sistema redirecionou após salvar as alterações.
        self.assertRedirects(
            response,
            reverse('chamados:equipamento_list')
        )

        # Atualiza os dados do objeto com as informações do banco.
        self.equipamento.refresh_from_db()

        # Verifica se a marca e o modelo foram realmente atualizados.
        self.assertEqual(self.equipamento.marca, 'Intelbras')
        self.assertEqual(self.equipamento.modelo, 'Action RG 1200')

        # Confirma que a edição não criou um segundo equipamento.
        self.assertEqual(Equipamento.objects.count(), 1)

    def test_editar_equipamento_com_dados_invalidos(self):
        """
        Verifica se o sistema impede a atualização de um equipamento
        quando os dados enviados não respeitam as regras de negócio.
        """

        # Obtém a URL de edição do equipamento.
        url = reverse(
            'chamados:equipamento_update',
            args=[self.equipamento.pk]
        )

        # Prepara dados inválidos: equipamento em estoque
        # não pode estar associado a um cliente.
        dados = {
            'tipo': 'Roteador',
            'marca': 'Intelbras',
            'modelo': 'Action RG 1200',
            'mac': '00:1A:2B:3C:4D:5E',
            'num_serie': 'SERIE-VIEW-001',
            'status': 'ESTOQUE',
            'cliente': str(self.cliente.pk),
        }

        # Envia os dados inválidos através de uma requisição POST.
        response = self.client.post(url, dados)

        # Verifica se a página foi apresentada novamente,
        # indicando que o formulário não foi aceito.
        self.assertEqual(response.status_code, 200)

        # Verifica se o formulário identificou o erro no campo cliente.
        self.assertIn('cliente', response.context['form'].errors)

        # Atualiza o objeto com os dados armazenados no banco.
        self.equipamento.refresh_from_db()

        # Confirma que os dados originais não foram modificados.
        self.assertEqual(self.equipamento.marca, 'TP-Link')
        self.assertEqual(self.equipamento.modelo, 'Archer C6')
        self.assertEqual(self.equipamento.status, 'ESTOQUE')

        # Confirma que nenhum cliente foi associado ao equipamento.
        self.assertIsNone(self.equipamento.cliente)

    def test_acessar_confirmacao_exclusao_equipamento(self):
        """
        Verifica se a página de confirmação de exclusão
        é exibida corretamente sem remover o equipamento.
        """

        # Obtém a URL de exclusão utilizando o nome registrado no urls.py.
        url = reverse(
            'chamados:equipamento_delete',
            args=[self.equipamento.pk]
        )

        # Simula uma requisição GET para acessar a página de confirmação.
        response = self.client.get(url)

        # Verifica se a página foi carregada com sucesso.
        self.assertEqual(response.status_code, 200)

        # Verifica se os dados do equipamento aparecem na página.
        self.assertContains(response, 'Archer C6')
        self.assertContains(response, 'Confirmar Exclusão')

        # Confirma que apenas acessar a página não excluiu o equipamento.
        self.assertTrue(
            Equipamento.objects.filter(pk=self.equipamento.pk).exists()
        )

    def test_excluir_equipamento(self):
        """
        Verifica se um equipamento é removido corretamente
        após a confirmação da exclusão.
        """

        # Obtém a URL de exclusão do equipamento.
        url = reverse(
            'chamados:equipamento_delete',
            args=[self.equipamento.pk]
        )

        # Envia uma requisição POST simulando a confirmação da exclusão.
        response = self.client.post(url)

        # Verifica se o sistema redirecionou após a exclusão.
        self.assertRedirects(
            response,
            reverse('chamados:equipamento_list')
        )

        # Confirma que o equipamento não existe mais no banco de dados.
        self.assertFalse(
            Equipamento.objects.filter(pk=self.equipamento.pk).exists()
        )

    def test_excluir_equipamento_preserva_chamados(self):
        """
        Verifica se os chamados associados a um equipamento
        continuam existindo após a exclusão desse equipamento.
        """

        # Cria um chamado associado ao cliente e ao equipamento.
        chamado = Chamado.objects.create(
            protocolo='CHAMADO-TESTE-001',
            cliente=self.cliente,
            equipamento=self.equipamento,
            tipo_problema='Falha na conexão',
            prioridade='ALTA',
            descricao='Equipamento apresentando falhas de conexão.',
        )

        # Obtém a URL de exclusão do equipamento.
        url = reverse(
            'chamados:equipamento_delete',
            args=[self.equipamento.pk]
        )

        # Confirma a exclusão do equipamento através de uma requisição POST.
        response = self.client.post(url)

        # Verifica se o sistema redirecionou para a listagem.
        self.assertRedirects(
            response,
            reverse('chamados:equipamento_list')
        )

        # Atualiza o chamado com os dados armazenados no banco.
        chamado.refresh_from_db()

        # Confirma que o equipamento foi removido.
        self.assertFalse(
            Equipamento.objects.filter(pk=self.equipamento.pk).exists()
        )

        # Confirma que o chamado continua cadastrado.
        self.assertTrue(
            Chamado.objects.filter(pk=chamado.pk).exists()
        )

        # Confirma que o chamado não possui mais equipamento associado.
        self.assertIsNone(chamado.equipamento)
