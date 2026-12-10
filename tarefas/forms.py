from django import forms
from django.core.exceptions import ValidationError

from .models import Task


class TaskForm(forms.ModelForm):
    TITULO_MAX_LENGTH = 100

    class Meta:
        model = Task
        fields = ["titulo", "descricao", "concluida"]
        labels = {
            "titulo": "Titulo",
            "descricao": "Descricao",
            "concluida": "Marcar como concluida",
        }
        help_texts = {
            "titulo": "Use um nome curto e objetivo para facilitar a leitura.",
            "descricao": "Opcional: adicione contexto para executar a tarefa.",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"placeholder": "Ex.: Revisar proposta comercial"}),
            "descricao": forms.Textarea(
                attrs={
                    "placeholder": "Descreva os detalhes importantes",
                    "rows": 4,
                }
            ),
        }

    def clean_titulo(self):
        titulo = self.cleaned_data["titulo"].strip()

        if not titulo:
            raise ValidationError("O titulo nao pode ficar vazio ou conter apenas espacos.")

        if len(titulo) < 3:
            raise ValidationError("O titulo deve ter pelo menos 3 caracteres.")

        if len(titulo) > self.TITULO_MAX_LENGTH:
            raise ValidationError(
                f"O titulo deve ter no maximo {self.TITULO_MAX_LENGTH} caracteres "
                f"(tem {len(titulo)})."
            )

        return titulo

    def clean_descricao(self):
        descricao = self.cleaned_data.get("descricao", "")
        return descricao.strip()
