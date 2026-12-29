import importlib
import os
from html import unescape
from unittest import mock
from urllib.parse import quote, urlencode

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from config import settings as settings_module

from .forms import TaskForm
from .models import Task

class TaskModelTest(TestCase):
    def test_str_retorna_titulo(self):
        task = Task(titulo="Estudar Django")
        self.assertEqual(str(task), "Estudar Django")

class TaskFormTest(SimpleTestCase):
    ''' Confere a validacao de titulo em TaskForm.clean_titulo: titulo vazio
    ou so com espacos deve invalidar o formulario, e um titulo valido com
    espacos nas pontas deve ser aceito e normalizado (strip).
    '''

    def test_titulo_vazio_invalida_o_formulario(self):
        form = TaskForm(data={"titulo": "", "descricao": "", "concluida": False})

        self.assertFalse(form.is_valid())
        self.assertIn("titulo", form.errors)

    def test_titulo_somente_espacos_invalida_o_formulario(self):
        form = TaskForm(data={"titulo": "   ", "descricao": "", "concluida": False})

        self.assertFalse(form.is_valid())
        self.assertIn("titulo", form.errors)

    def test_titulo_curto_demais_invalida_o_formulario(self):
        form = TaskForm(data={"titulo": "ab", "descricao": "", "concluida": False})

        self.assertFalse(form.is_valid())
        self.assertIn("titulo", form.errors)

    def test_titulo_valido_com_espacos_nas_pontas_e_aceito_e_normalizado(self):
        form = TaskForm(data={"titulo": "  Revisar PR  ", "descricao": "", "concluida": False})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["titulo"], "Revisar PR")


class TaskEditTitleValidationTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.task = Task.objects.create(
            titulo="Revisar proposta",
            descricao="Texto original",
            concluida=True,
        )

    def test_editar_aceita_titulo_de_100_caracteres_apos_aparar_espacos(self):
        titulo = "a" * 100
        response = self.client.post(
            reverse("tarefas:editar", args=[self.task.pk]),
            {"titulo": f"  {titulo}  ", "concluida": "on"},
        )

        self.assertRedirects(response, reverse("tarefas:lista"))
        self.task.refresh_from_db()
        self.assertEqual(self.task.titulo, titulo)

    def test_editar_rejeita_titulo_de_101_caracteres_sem_alterar_a_tarefa(self):
        response = self.client.post(
            reverse("tarefas:editar", args=[self.task.pk]),
            {"titulo": "a" * 101, "descricao": "Texto alterado"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("titulo", response.context["form"].errors)
        self.task.refresh_from_db()
        self.assertEqual(self.task.titulo, "Revisar proposta")
        self.assertEqual(self.task.descricao, "Texto original")
        self.assertTrue(self.task.concluida)


class TaskListViewTest(TestCase):
    def test_lista_filtrada_mantem_metricas_globais_e_resultados_filtrados(self):
        Task.objects.create(titulo="Planejar sprint", concluida=False)
        Task.objects.create(titulo="Revisar entrega", concluida=True)
        Task.objects.create(titulo="Planejar retro", concluida=False)

        response = self.client.get(reverse("tarefas:lista"), {"q": "Planejar", "status": "pendentes"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tasks"], 3)
        self.assertEqual(response.context["total_done"], 1)
        self.assertEqual(response.context["total_pending"], 2)
        self.assertEqual(response.context["result_count"], 2)
        self.assertEqual(response.context["paginator"].count, 2)

    def test_paginacao_preserva_a_busca_e_o_filtro_de_status(self):
        query = "Café & revisão"
        titles = [f"{query} {number}" for number in range(7)]
        Task.objects.bulk_create([Task(titulo=title) for title in titles])
        Task.objects.create(titulo=f"{query} concluída", concluida=True)
        Task.objects.create(titulo="Outra tarefa pendente")

        list_url = reverse("tarefas:lista")
        filters = {"q": query, "status": "pendentes"}
        next_page = f"?page=2&{urlencode(filters)}"
        previous_page = f"?page=1&{urlencode(filters)}"

        first = self.client.get(list_url, filters)

        self.assertEqual(first.status_code, 200)
        self.assertIn(f'href="{next_page}"', unescape(first.content.decode(first.charset)))

        second = self.client.get(f"{list_url}{next_page}")

        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.context["page_obj"].number, 2)
        self.assertEqual(second.context["result_count"], 7)
        self.assertEqual(len(second.context["tasks"]), 1)
        self.assertIn(second.context["tasks"][0].titulo, titles)
        self.assertIn(f'href="{previous_page}"', unescape(second.content.decode(second.charset)))

    def test_lista_e_paginada_em_seis_itens(self):
        for index in range(7):
            Task.objects.create(titulo=f"Tarefa {index}")

        response = self.client.get(reverse("tarefas:lista"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(response.context["page_obj"].paginator.num_pages, 2)
        self.assertEqual(len(response.context["tasks"]), 6)

class TaskActionViewTest(TestCase):
    def test_toggle_status_redireciona_para_next_url_valida(self):
        task = Task.objects.create(titulo="Atualizar status")
        next_url = f"{reverse('tarefas:lista')}?status=pendentes&q=Atualizar"

        response = self.client.post(
            reverse("tarefas:alternar_status", args=[task.pk]),
            {"next": next_url},
        )

        task.refresh_from_db()
        self.assertTrue(task.concluida)
        self.assertRedirects(response, next_url)

    def test_toggle_status_aceita_next_url_codificada(self):
        task = Task.objects.create(titulo="Atualizar status com next codificada")
        next_url = f"{reverse('tarefas:lista')}?status=pendentes&q=Atualizar"

        response = self.client.post(
            reverse("tarefas:alternar_status", args=[task.pk]),
            {"next": quote(next_url, safe="")},
        )

        self.assertRedirects(response, next_url)

    def test_toggle_status_ignora_next_url_insegura(self):
        task = Task.objects.create(titulo="Atualizar status sem sair da app")

        response = self.client.post(
            reverse("tarefas:alternar_status", args=[task.pk]),
            {"next": "//example.com/fora"},
        )

        self.assertRedirects(response, reverse("tarefas:lista"))

    def test_excluir_mostra_cancelamento_seguro_quando_next_e_invalida(self):
        task = Task.objects.create(titulo="Excluir sem redirecionamento externo")

        response = self.client.get(
            reverse("tarefas:excluir", args=[task.pk]),
            {"next": "//example.com/fora"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["safe_next_url"], "")
        self.assertEqual(response.context["cancel_url"], reverse("tarefas:lista"))

    def test_excluir_redireciona_para_next_url_valida(self):
        task = Task.objects.create(titulo="Excluir e voltar para a lista filtrada")
        next_url = f"{reverse('tarefas:lista')}?status=pendentes"

        response = self.client.post(
            reverse("tarefas:excluir", args=[task.pk]),
            {"next": next_url},
        )

        self.assertRedirects(response, next_url)
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

class SettingsEnvironmentTest(TestCase):
    ''' Confere que DEBUG e ALLOWED_HOSTS sao calculados a partir de
    variaveis de ambiente em config/settings.py, com valores seguros por
    padrao quando essas variaveis nao estao definidas.
    '''

    def _reload_settings(self):
        importlib.reload(settings_module)
        self.addCleanup(importlib.reload, settings_module)

    def test_debug_padrao_e_false_sem_variavel_de_ambiente(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("DEBUG", None)
            self._reload_settings()
            self.assertFalse(settings_module.DEBUG)

    def test_debug_e_true_quando_variavel_de_ambiente_e_true(self):
        with mock.patch.dict(os.environ, {"DEBUG": "True"}):
            self._reload_settings()
            self.assertTrue(settings_module.DEBUG)

    def test_allowed_hosts_padrao_e_vazio_sem_variavel_de_ambiente(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("ALLOWED_HOSTS", None)
            self._reload_settings()
            self.assertEqual(settings_module.ALLOWED_HOSTS, [])

    def test_allowed_hosts_e_lista_separada_por_virgula_e_sem_espacos(self):
        with mock.patch.dict(os.environ, {"ALLOWED_HOSTS": "a.com, b.com ,c.com"}):
            self._reload_settings()
            self.assertEqual(settings_module.ALLOWED_HOSTS, ["a.com", "b.com", "c.com"])
