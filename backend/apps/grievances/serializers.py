from rest_framework import serializers

from apps.common.utils import generate_reference_code

from .models import Grievance, GrievanceComment


class GrievanceCommentSerializer(serializers.ModelSerializer):
    author_email = serializers.CharField(source="author.email", read_only=True)
    author_name = serializers.CharField(source="author.full_name", read_only=True)

    class Meta:
        model = GrievanceComment
        fields = [
            "id",
            "author_email",
            "author_name",
            "comment",
            "status_snapshot",
            "created_at",
        ]


class GrievanceSerializer(serializers.ModelSerializer):
    beneficiary_code = serializers.CharField(
        source="beneficiary.beneficiary_code", read_only=True
    )
    beneficiary_name = serializers.CharField(
        source="beneficiary.full_name", read_only=True
    )
    shop_code = serializers.CharField(source="shop.shop_code", read_only=True)
    assigned_to_email = serializers.CharField(
        source="assigned_to.email", read_only=True
    )
    comments = GrievanceCommentSerializer(many=True, read_only=True)

    class Meta:
        model = Grievance
        fields = [
            "id",
            "reference_number",
            "beneficiary",
            "beneficiary_code",
            "beneficiary_name",
            "shop",
            "shop_code",
            "category",
            "priority",
            "subject",
            "description",
            "status",
            "assigned_to",
            "assigned_to_email",
            "resolution_notes",
            "escalated",
            "comments",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "reference_number",
            "status",
            "escalated",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        validated_data["reference_number"] = generate_reference_code("GRV")
        return super().create(validated_data)
