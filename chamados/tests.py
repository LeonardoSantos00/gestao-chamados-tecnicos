
from decimal import Decimal

from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.test import TestCase
from django.urls import reverse

from chamados.forms.forms_equipamentos import EquipamentoForm
from chamados.forms.forms_tecnicos import (
    UsuarioTecnicoForm,
    UsuarioTecnicoUpdateForm,
)
from chamados.models import (
    Chamado,
    Cliente,
    Equipamento,
    Plano,
    Tecnico,
)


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


class TecnicoUpdateViewTests(TestCase):
    """
    Testa o funcionamento da edição dos dados de um técnico.

    Verifica a atualização da conta de acesso e do perfil profissional,
    além de garantir que dados inválidos não alterem os registros.
    """

    def setUp(self):
        """
        Cria um usuário e um técnico para serem utilizados
        nos testes de edição.
        """

        self.usuario = User.objects.create_user(
            username='tecnico_original',
            password='SenhaSegura!2026',
            first_name='Carlos',
            last_name='Silva',
            email='carlos@example.com',
        )

        self.tecnico = Tecnico.objects.create(
            usuario=self.usuario,
            matricula='TEC-010',
            telefone='77999999999',
            especialidade='Instalação de fibra óptica',
            ativo=True,
        )

    def dados_edicao(self, **kwargs):
        """
        Monta os dados enviados aos formulários de edição.

        Permite substituir valores específicos para testar
        diferentes situações de validação.
        """

        dados = {
            'username': 'tecnico_atualizado',
            'first_name': 'Joao',
            'last_name': 'Santos',
            'email': 'joao@example.com',
            'matricula': 'TEC-011',
            'telefone': '77988888888',
            'especialidade': 'Manutenção de redes',
            'ativo': 'on',
        }

        dados.update(kwargs)

        return dados

    def test_acessar_edicao_tecnico(self):
        """
        Verifica se a página de edição apresenta os dados
        atuais da conta e do perfil profissional.
        """

        response = self.client.get(
            reverse(
                'chamados:tecnico_update',
                kwargs={'id': self.tecnico.id},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'tecnicos/form_tecnico.html',
        )

        self.assertTrue(response.context['edicao'])

        self.assertEqual(
            response.context['usuario_form'].instance,
            self.usuario,
        )

        self.assertEqual(
            response.context['tecnico_form'].instance,
            self.tecnico,
        )

        self.assertContains(response, 'Editar Técnico')

    def test_editar_tecnico_com_dados_validos(self):
        """
        Verifica se os dados da conta e do perfil profissional
        são atualizados corretamente.
        """

        senha_original = self.usuario.password

        response = self.client.post(
            reverse(
                'chamados:tecnico_update',
                kwargs={'id': self.tecnico.id},
            ),
            data=self.dados_edicao(),
        )

        self.assertRedirects(
            response,
            reverse('chamados:tecnico_list'),
        )

        self.usuario.refresh_from_db()
        self.tecnico.refresh_from_db()

        # Verifica se os dados da conta foram atualizados.
        self.assertEqual(self.usuario.username, 'tecnico_atualizado')
        self.assertEqual(self.usuario.first_name, 'Joao')
        self.assertEqual(self.usuario.last_name, 'Santos')
        self.assertEqual(self.usuario.email, 'joao@example.com')

        # Verifica se os dados profissionais foram atualizados.
        self.assertEqual(self.tecnico.matricula, 'TEC-011')
        self.assertEqual(self.tecnico.telefone, '77988888888')
        self.assertEqual(
            self.tecnico.especialidade,
            'Manutenção de redes',
        )

        # Confirma que a senha original não foi modificada.
        self.assertEqual(self.usuario.password, senha_original)
        self.assertTrue(self.usuario.check_password('SenhaSegura!2026'))

        # Confirma que a edição não criou outro usuário ou técnico.
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Tecnico.objects.count(), 1)

    def test_editar_tecnico_com_usuario_duplicado(self):
        """
        Um nome de usuário já utilizado deve impedir
        a atualização dos dados.
        """

        User.objects.create_user(
            username='usuario_ocupado',
            password='OutraSenha!2026',
        )

        response = self.client.post(
            reverse(
                'chamados:tecnico_update',
                kwargs={'id': self.tecnico.id},
            ),
            data=self.dados_edicao(
                username='usuario_ocupado',
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'username',
            response.context['usuario_form'].errors,
        )

        self.usuario.refresh_from_db()
        self.tecnico.refresh_from_db()

        # Confirma que os dados originais foram preservados.
        self.assertEqual(self.usuario.username, 'tecnico_original')
        self.assertEqual(self.tecnico.matricula, 'TEC-010')

    def test_editar_tecnico_com_matricula_duplicada(self):
        """
        Uma matrícula já cadastrada deve impedir a atualização
        tanto do perfil profissional quanto da conta de acesso.
        """

        outro_usuario = User.objects.create_user(
            username='outro_tecnico',
            password='OutraSenha!2026',
        )

        Tecnico.objects.create(
            usuario=outro_usuario,
            matricula='TEC-020',
            telefone='77977777777',
            especialidade='Manutenção',
            ativo=True,
        )

        response = self.client.post(
            reverse(
                'chamados:tecnico_update',
                kwargs={'id': self.tecnico.id},
            ),
            data=self.dados_edicao(
                matricula='TEC-020',
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'matricula',
            response.context['tecnico_form'].errors,
        )

        self.usuario.refresh_from_db()
        self.tecnico.refresh_from_db()

        # Confirma que nenhuma das duas partes foi atualizada.
        self.assertEqual(self.usuario.username, 'tecnico_original')
        self.assertEqual(self.tecnico.matricula, 'TEC-010')

    def test_editar_tecnico_inexistente(self):
        """
        A tentativa de editar um técnico inexistente deve retornar 404.
        """

        response = self.client.get(
            reverse(
                'chamados:tecnico_update',
                kwargs={'id': 9999},
            )
        )

        self.assertEqual(response.status_code, 404)


class TecnicoDeleteViewTests(TestCase):
    """
    Testa o funcionamento da exclusão de técnicos.

    Verifica se a confirmação é apresentada corretamente,
    se a exclusão remove a conta e o perfil profissional
    e se técnicos associados a chamados não podem ser excluídos.
    """

    def setUp(self):
        """
        Prepara um usuário e um técnico para os testes de exclusão.
        """

        self.usuario = User.objects.create_user(
            username='tecnico_exclusao',
            password='SenhaSegura!2026',
            first_name='Carlos',
            last_name='Silva',
            email='carlos@example.com',
        )

        self.tecnico = Tecnico.objects.create(
            usuario=self.usuario,
            matricula='TEC-030',
            telefone='77999999999',
            especialidade='Instalação de fibra óptica',
            ativo=True,
        )

    def criar_chamado_com_tecnico(self):
        """
        Cria um chamado associado ao técnico para testar
        a proteção contra exclusão de registros com histórico.
        """

        plano = Plano.objects.create(
            nome='Plano de Teste',
            velocidade_download=500,
            velocidade_upload=250,
            preco_mensal=Decimal('99.90'),
            ativo=True,
        )

        cliente = Cliente.objects.create(
            nome='Cliente de Teste',
            cpf='123.456.789-00',
            email='cliente.teste@example.com',
            telefone='77988888888',
            endereco='Rua de Teste, 100',
            bairro='Centro',
            cidade='Guanambi',
            plano=plano,
        )

        chamado = Chamado.objects.create(
            protocolo='CHAMADO-TEC-001',
            cliente=cliente,
            tipo_problema='Falha na conexão',
            prioridade='ALTA',
            descricao='Chamado utilizado para testar a exclusão de técnicos.',
        )

        # Associa o técnico ao chamado.
        chamado.tecnicos.add(self.tecnico)

        return chamado

    def test_acessar_confirmacao_exclusao_tecnico(self):
        """
        Verifica se a página de confirmação é exibida
        sem excluir o técnico ou sua conta de usuário.
        """

        url = reverse(
            'chamados:tecnico_delete',
            kwargs={'id': self.tecnico.id},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'tecnicos/confirmar_exclusao_tecnico.html',
        )

        self.assertContains(response, 'Carlos')
        self.assertContains(response, 'TEC-030')
        self.assertContains(response, 'Confirmar Exclusão')

        # Confirma que o acesso à página não excluiu os registros.
        self.assertTrue(
            Tecnico.objects.filter(pk=self.tecnico.pk).exists()
        )

        self.assertTrue(
            User.objects.filter(pk=self.usuario.pk).exists()
        )

    def test_excluir_tecnico_sem_chamados(self):
        """
        Verifica se a exclusão remove corretamente
        o perfil profissional e a conta de usuário.
        """

        url = reverse(
            'chamados:tecnico_delete',
            kwargs={'id': self.tecnico.id},
        )

        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse('chamados:tecnico_list'),
        )

        # Confirma que o perfil profissional foi removido.
        self.assertFalse(
            Tecnico.objects.filter(pk=self.tecnico.pk).exists()
        )

        # Confirma que a conta de usuário também foi removida.
        self.assertFalse(
            User.objects.filter(pk=self.usuario.pk).exists()
        )

    def test_bloquear_exclusao_tecnico_com_chamados(self):
        """
        Verifica se o sistema impede a exclusão de um técnico
        que possui chamados associados, preservando o histórico.
        """

        chamado = self.criar_chamado_com_tecnico()

        url = reverse(
            'chamados:tecnico_delete',
            kwargs={'id': self.tecnico.id},
        )

        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse(
                'chamados:tecnico_detail',
                kwargs={'id': self.tecnico.id},
            ),
        )

        # Confirma que o perfil profissional foi preservado.
        self.assertTrue(
            Tecnico.objects.filter(pk=self.tecnico.pk).exists()
        )

        # Confirma que a conta de usuário foi preservada.
        self.assertTrue(
            User.objects.filter(pk=self.usuario.pk).exists()
        )

        # Confirma que o chamado continua cadastrado.
        self.assertTrue(
            Chamado.objects.filter(pk=chamado.pk).exists()
        )

        # Confirma que o relacionamento entre técnico e chamado foi preservado.
        self.assertTrue(
            chamado.tecnicos.filter(pk=self.tecnico.pk).exists()
        )

        # Confirma que a mensagem de bloqueio foi registrada.
        mensagens = list(get_messages(response.wsgi_request))

        self.assertTrue(
            any(
                'Não é possível excluir este técnico' in str(mensagem)
                for mensagem in mensagens
            )
        )

    def test_excluir_tecnico_inexistente(self):
        """
        Verifica se a tentativa de acessar a exclusão
        de um técnico inexistente retorna erro 404.
        """

        response = self.client.get(
            reverse(
                'chamados:tecnico_delete',
                kwargs={'id': 9999},
            )
        )

        self.assertEqual(response.status_code, 404)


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
