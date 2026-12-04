
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from chamados.forms.forms_equipamentos import EquipamentoForm
from chamados.forms.forms_tecnicos import UsuarioTecnicoForm
from chamados.models import Cliente, Plano, Tecnico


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


class UsuarioTecnicoFormTests(TestCase):
    """
    Testa as validações do formulário de criação de usuários
    para os técnicos do sistema.
    """

    def dados_usuario(self, **kwargs):
        """
        Monta os dados necessários para testar o formulário.

        Permite substituir valores específicos para testar
        diferentes situações de validação.
        """

        dados = {
            'username': 'tecnico_teste',
            'first_name': 'Joao',
            'last_name': 'Silva',
            'email': 'joao.teste@example.com',
            'password1': 'R3de!Fibra#2026',
            'password2': 'R3de!Fibra#2026',
        }

        dados.update(kwargs)

        return dados

    def test_cadastro_usuario_valido(self):
        """Usuário com dados válidos deve ser aceito e salvo."""

        form = UsuarioTecnicoForm(data=self.dados_usuario())

        self.assertTrue(form.is_valid())

        usuario = form.save()

        self.assertEqual(usuario.username, 'tecnico_teste')
        self.assertEqual(usuario.first_name, 'Joao')
        self.assertEqual(usuario.last_name, 'Silva')
        self.assertEqual(usuario.email, 'joao.teste@example.com')

        # Verifica se a senha foi armazenada corretamente.
        self.assertTrue(
            usuario.check_password('R3de!Fibra#2026')
        )

    def test_senhas_diferentes(self):
        """O formulário deve rejeitar senhas que não coincidem."""

        form = UsuarioTecnicoForm(
            data=self.dados_usuario(
                password2='OutraSenha!2026',
            )
        )

        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)

    def test_senha_fraca(self):
        """O formulário deve rejeitar senhas que não atendem às regras."""

        form = UsuarioTecnicoForm(
            data=self.dados_usuario(
                password1='123',
                password2='123',
            )
        )

        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)

    def test_usuario_duplicado(self):
        """O formulário deve rejeitar um nome de usuário já cadastrado."""

        User.objects.create_user(
            username='tecnico_teste',
            password='OutraSenha!2026',
        )

        form = UsuarioTecnicoForm(data=self.dados_usuario())

        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)


class TecnicoViewTests(TestCase):
    """
    Testa as Views responsáveis pela listagem, cadastro
    e visualização dos técnicos.
    """

    def setUp(self):
        """
        Prepara um técnico para os testes de listagem
        e visualização de detalhes.
        """

        self.usuario = User.objects.create_user(
            username='tecnico_existente',
            password='SenhaSegura!2026',
            first_name='Carlos',
            last_name='Silva',
            email='carlos@example.com',
        )

        self.tecnico = Tecnico.objects.create(
            usuario=self.usuario,
            matricula='TEC-001',
            telefone='77999999999',
            especialidade='Instalação de fibra óptica',
            ativo=True,
        )

    def dados_tecnico(self, **kwargs):
        """
        Monta os dados necessários para cadastrar um técnico.

        Permite substituir valores específicos durante os testes.
        """

        dados = {
            'username': 'novo_tecnico',
            'first_name': 'Joao',
            'last_name': 'Santos',
            'email': 'joao@example.com',
            'password1': 'R3de!Fibra#2026',
            'password2': 'R3de!Fibra#2026',
            'matricula': 'TEC-002',
            'telefone': '77988888888',
            'especialidade': 'Manutenção de redes',
            'ativo': 'on',
        }

        dados.update(kwargs)

        return dados

    def test_listagem_tecnicos(self):
        """A página de listagem deve apresentar os técnicos cadastrados."""

        response = self.client.get(
            reverse('chamados:tecnico_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tecnicos/tecnicos.html')
        self.assertContains(response, 'Carlos')
        self.assertContains(response, 'TEC-001')

    def test_acesso_formulario_cadastro(self):
        """A página de cadastro deve apresentar os dois formulários."""

        response = self.client.get(
            reverse('chamados:tecnico_create')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tecnicos/form_tecnico.html')
        self.assertIn('usuario_form', response.context)
        self.assertIn('tecnico_form', response.context)

    def test_cadastro_tecnico_valido(self):
        """
        O cadastro válido deve criar a conta de usuário
        e o perfil profissional do técnico.
        """

        response = self.client.post(
            reverse('chamados:tecnico_create'),
            data=self.dados_tecnico(),
        )

        self.assertRedirects(
            response,
            reverse('chamados:tecnico_list'),
        )

        usuario = User.objects.get(username='novo_tecnico')

        tecnico = Tecnico.objects.get(usuario=usuario)

        self.assertEqual(tecnico.matricula, 'TEC-002')
        self.assertEqual(tecnico.especialidade, 'Manutenção de redes')
        self.assertTrue(usuario.check_password('R3de!Fibra#2026'))

    def test_cadastro_com_senha_invalida(self):
        """
        Senhas diferentes devem impedir o cadastro
        do usuário e do perfil profissional.
        """

        response = self.client.post(
            reverse('chamados:tecnico_create'),
            data=self.dados_tecnico(
                password2='OutraSenha!2026',
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Tecnico.objects.count(), 1)

    def test_cadastro_com_matricula_duplicada(self):
        """
        Uma matrícula já cadastrada deve impedir a criação
        do técnico e também da nova conta de usuário.
        """

        response = self.client.post(
            reverse('chamados:tecnico_create'),
            data=self.dados_tecnico(
                matricula='TEC-001',
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'matricula',
            response.context['tecnico_form'].errors,
        )

        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Tecnico.objects.count(), 1)

    def test_visualizacao_detalhes_tecnico(self):
        """A página de detalhes deve apresentar os dados do técnico."""

        response = self.client.get(
            reverse(
                'chamados:tecnico_detail',
                kwargs={'id': self.tecnico.id},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'tecnicos/detalhe_tecnico.html',
        )
        self.assertContains(response, 'Carlos')
        self.assertContains(response, 'TEC-001')
        self.assertContains(response, 'Instalação de fibra óptica')

    def test_detalhes_tecnico_inexistente(self):
        """A tentativa de acessar um técnico inexistente deve retornar 404."""

        response = self.client.get(
            reverse(
                'chamados:tecnico_detail',
                kwargs={'id': 9999},
            )
        )

        self.assertEqual(response.status_code, 404)
