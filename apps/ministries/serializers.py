from rest_framework import serializers
from .models import Ministry


class SubMinistrySerializer(serializers.ModelSerializer):
    """Lightweight representation of a sub-ministry, nested under its parent.

    Deliberately excludes `sub_ministries` itself — nesting stops at one level,
    so this never recurses.
    """
    leader_name = serializers.ReadOnlyField(source='leader.full_name')
    leader_title = serializers.ReadOnlyField(source='leader.role_title')
    leader_photo = serializers.SerializerMethodField()
    poster_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Ministry
        fields = [
            'id', 'name', 'description', 'leader', 'leader_name', 'leader_title',
            'leader_photo', 'parent', 'slug', 'is_permanent', 'meeting_day', 'meeting_time', 'location',
            'poster_image', 'poster_image_url', 'created_at', 'updated_at',
        ]

    def get_leader_photo(self, obj):
        if obj.leader and obj.leader.photo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.leader.photo.url) if request else obj.leader.photo.url
        return None

    def get_poster_image_url(self, obj):
        if obj.poster_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.poster_image.url) if request else obj.poster_image.url
        return None


class MinistrySerializer(serializers.ModelSerializer):
    leader_name = serializers.ReadOnlyField(source='leader.full_name')
    leader_title = serializers.ReadOnlyField(source='leader.role_title')
    leader_photo = serializers.SerializerMethodField()
    poster_image_url = serializers.SerializerMethodField()
    parent_name = serializers.ReadOnlyField(source='parent.name')
    sub_ministries = SubMinistrySerializer(many=True, read_only=True)

    class Meta:
        model = Ministry
        fields = [
            'id', 'name', 'description', 'leader', 'leader_name', 'leader_title',
            'leader_photo', 'slug', 'is_permanent', 'meeting_day', 'meeting_time', 'location',
            'parent', 'parent_name', 'sub_ministries',
            'poster_image', 'poster_image_url', 'created_at', 'updated_at',
        ]
        read_only_fields = ['slug', 'is_permanent']

    def get_leader_photo(self, obj):
        if obj.leader and obj.leader.photo:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.leader.photo.url) if request else obj.leader.photo.url
        return None

    def get_poster_image_url(self, obj):
        if obj.poster_image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.poster_image.url) if request else obj.poster_image.url
        return None

    def validate(self, attrs):
        instance = self.instance
        if instance is None:
            if not attrs.get('parent'):
                raise serializers.ValidationError(
                    {'parent': 'New ministries must be sub-ministries. Choose a main ministry.'})
            return attrs
        if instance.is_permanent:
            if 'name' in attrs and attrs['name'] != instance.name:
                raise serializers.ValidationError({'name': 'A permanent ministry cannot be renamed.'})
            if 'parent' in attrs and attrs['parent'] != instance.parent:
                raise serializers.ValidationError({'parent': 'A permanent ministry cannot be moved.'})
        elif 'parent' in attrs and attrs['parent'] is None and instance.parent_id:
            raise serializers.ValidationError({'parent': 'A sub-ministry must stay under a main ministry.'})
        return attrs

    def validate_parent(self, value):
        if value is None:
            return value
        if self.instance and value.pk == self.instance.pk:
            raise serializers.ValidationError('A ministry cannot be its own parent.')
        # Nesting is one level deep only: a ministry that is already a sub-ministry
        # (i.e. has its own parent) cannot be used as someone else's parent.
        if value.parent_id is not None:
            raise serializers.ValidationError(
                'This ministry is already a sub-ministry, so other ministries cannot be nested under it. '
                'Only a top-level ministry can be chosen as a parent.'
            )
        if self.instance and self.instance.sub_ministries.exists():
            raise serializers.ValidationError(
                'This ministry already has sub-ministries of its own, so it cannot become a sub-ministry itself.'
            )
        return value
