"""Clip creator settings shared by every editorial host.

One unified attribute set, chosen per host and task type by profiles. The
keys are the pre-create attribute keys of the clip creators, so a profile
is the creator's preset as it is.
"""
from ayon_server.settings import (
    BaseSettingsModel,
    SettingsField,
    task_types_enum,
)


def clip_creator_hosts_enum() -> list[dict[str, str]]:
    """Hosts with the shared clip creator (`HOSTS` in `shots/options.py`)."""
    return [
        {"value": "flame", "label": "Flame"},
        {"value": "hiero", "label": "Hiero"},
    ]


def clip_creator_overrides_enum() -> list[dict[str, str]]:
    """Attributes the artist may change in the clip creator."""
    return [
        {"value": "hierarchy", "label": "Shot parent hierarchy"},
        {"value": "useShotName", "label": "Use shot name (Flame)"},
        {"value": "clipRename", "label": "Rename clips"},
        {"value": "clipName", "label": "Clip name template"},
        {"value": "segmentIndex", "label": "Accept segment order (Flame)"},
        {"value": "countFrom", "label": "Count sequence from"},
        {"value": "countSteps", "label": "Stepping number"},
        {"value": "folder", "label": "{folder}"},
        {"value": "episode", "label": "{episode}"},
        {"value": "sequence", "label": "{sequence}"},
        {"value": "track", "label": "{track}"},
        {"value": "shot", "label": "{shot}"},
        {"value": "vSyncOn", "label": "Enable vertical sync"},
        {"value": "clipVariant", "label": "Product variant"},
        {"value": "plate_product_type", "label": "Plate product type"},
        {
            "value": "reviewTrackRegexPattern",
            "label": "Review track pattern",
        },
        {"value": "export_audio", "label": "Include audio"},
        {"value": "sourceResolution", "label": "Source resolution"},
        {"value": "workfileFrameStart", "label": "Workfile start frame"},
        {"value": "handleStart", "label": "Handle start (head)"},
        {"value": "handleEnd", "label": "Handle end (tail)"},
        {"value": "includeHandles", "label": "Include handles"},
        {"value": "retimedHandles", "label": "Retimed handles"},
        {"value": "retimedFramerange", "label": "Retimed shot frame range"},
    ]


ALL_OVERRIDES = [item["value"] for item in clip_creator_overrides_enum()]


class ClipCreatorArtist(BaseSettingsModel):
    overrides: list[str] = SettingsField(
        default_factory=lambda: list(ALL_OVERRIDES),
        title="Artist can change",
        enum_resolver=clip_creator_overrides_enum,
        description=(
            "Attributes shown in the creator. The others are taken from"
            " this profile and hidden."
        ),
    )


class ClipCreatorNaming(BaseSettingsModel):
    hierarchy: str = SettingsField(
        "{folder}/{sequence}", title="Shot parent hierarchy",
    )
    useShotName: bool = SettingsField(
        False, title="Use shot name (Flame)",
    )
    clipRename: bool = SettingsField(True, title="Rename clips")
    clipName: str = SettingsField(
        "{track}{sequence}{shot}", title="Clip name template",
    )
    segmentIndex: bool = SettingsField(
        False, title="Accept segment order (Flame)",
    )
    countFrom: int = SettingsField(10, title="Count sequence from")
    countSteps: int = SettingsField(10, title="Stepping number")


class ClipCreatorTemplateKeys(BaseSettingsModel):
    folder: str = SettingsField("shots", title="{folder}")
    episode: str = SettingsField("ep01", title="{episode}")
    sequence: str = SettingsField("sq01", title="{sequence}")
    track: str = SettingsField("{_track_}", title="{track}")
    shot: str = SettingsField("sh###", title="{shot}")


class ClipCreatorProducts(BaseSettingsModel):
    vSyncOn: bool = SettingsField(False, title="Enable vertical sync")
    clip_variants: list[str] = SettingsField(
        default_factory=lambda: [
            "<track_name>", "main", "bg", "fg", "animatic"
        ],
        title="Product variants",
        description="`<track_name>` is replaced by the clip's track name.",
    )
    plate_product_types: list[str] = SettingsField(
        default_factory=list,
        title="Plate product types",
        description="Empty gives `plate`.",
    )
    reviewTrackRegexPattern: str = SettingsField(
        "<track_name>_ref", title="Review track pattern",
    )
    export_audio: bool = SettingsField(False, title="Include audio")
    sourceResolution: bool = SettingsField(
        False, title="Source resolution",
    )


class ClipCreatorFrames(BaseSettingsModel):
    workfileFrameStart: int = SettingsField(
        1001, title="Workfile start frame",
    )
    handleStart: int = SettingsField(10, title="Handle start (head)")
    handleEnd: int = SettingsField(10, title="Handle end (tail)")
    includeHandles: bool = SettingsField(
        False, title="Include handles",
        description="The workfile start frame includes the head handle.",
    )
    retimedHandles: bool = SettingsField(
        True, title="Retimed handles",
        description="Handles follow the clip speed.",
    )
    retimedFramerange: bool = SettingsField(
        True, title="Retimed shot frame range",
        description="The shot frame range is the retimed source length.",
    )


class ClipCreatorProfile(BaseSettingsModel):
    """Preset of the clip creator for some hosts and task types.

    Only the name and the filters are always visible; the attributes are
    in collapsible groups. The client flattens the groups into the
    creator's pre-create keys (`PROFILE_GROUPS` in `shots/options.py`).
    """

    name: str = SettingsField("", title="Name")
    host_names: list[str] = SettingsField(
        default_factory=list,
        title="Host names",
        description="Empty matches every host.",
        enum_resolver=clip_creator_hosts_enum,
    )
    task_types: list[str] = SettingsField(
        default_factory=list,
        title="Task types",
        enum_resolver=task_types_enum,
    )
    artist: ClipCreatorArtist = SettingsField(
        default_factory=ClipCreatorArtist, title="Artist options",
    )
    naming: ClipCreatorNaming = SettingsField(
        default_factory=ClipCreatorNaming,
        title="Shot hierarchy and rename",
    )
    template_keys: ClipCreatorTemplateKeys = SettingsField(
        default_factory=ClipCreatorTemplateKeys,
        title="Shot template keys",
    )
    products: ClipCreatorProducts = SettingsField(
        default_factory=ClipCreatorProducts,
        title="Vertical sync and products",
    )
    frames: ClipCreatorFrames = SettingsField(
        default_factory=ClipCreatorFrames,
        title="Frame ranges and retimes",
    )


class CreateShotClipModel(BaseSettingsModel):
    """Clip creator of every editorial host."""

    profiles: list[ClipCreatorProfile] = SettingsField(
        default_factory=list,
        title="Profiles",
        description=(
            "The most specific matching profile wins. Without a match the"
            " creator uses the defaults of a profile."
        ),
    )


class EditorialCreateModel(BaseSettingsModel):
    CreateShotClip: CreateShotClipModel = SettingsField(
        default_factory=CreateShotClipModel,
        title="Create Publishable Clip",
    )


# Each host's defaults before the MVP, so nothing changes for a studio
# without overrides.
_COMMON_DEFAULTS = {
    "artist": {"overrides": list(ALL_OVERRIDES)},
    "naming": {
        "hierarchy": "{folder}/{sequence}",
        "useShotName": False,
        "clipRename": True,
        "clipName": "{track}{sequence}{shot}",
        "segmentIndex": False,
        "countFrom": 10,
        "countSteps": 10,
    },
    "template_keys": {
        "folder": "shots",
        "episode": "ep01",
        "sequence": "sq01",
        "track": "{_track_}",
        "shot": "sh###",
    },
    "products": {
        "vSyncOn": False,
        "clip_variants": ["<track_name>", "main", "bg", "fg", "animatic"],
        "plate_product_types": [],
        "reviewTrackRegexPattern": "<track_name>_ref",
        "export_audio": False,
        "sourceResolution": False,
    },
    "frames": {
        "workfileFrameStart": 1001,
        "handleStart": 10,
        "handleEnd": 10,
        "includeHandles": False,
        "retimedHandles": True,
        # Hiero had no retimed frame range before the MVP.
        "retimedFramerange": False,
    },
}


def _profile(name, host_name, **groups):
    """A default profile: the common values with `groups` merged in."""
    profile = {
        "name": name,
        "host_names": [host_name],
        "task_types": [],
    }
    for group, values in _COMMON_DEFAULTS.items():
        profile[group] = {**values, **groups.get(group, {})}
    return profile


DEFAULT_CREATE_VALUES = {
    "CreateShotClip": {
        "profiles": [
            _profile("Hiero", "hiero"),
            _profile(
                "Flame", "flame",
                naming={
                    "useShotName": True,
                    "clipRename": False,
                    "clipName": "{sequence}{shot}",
                    "segmentIndex": True,
                },
                template_keys={"sequence": "a", "shot": "####"},
                frames={
                    "handleStart": 5,
                    "handleEnd": 5,
                    "retimedFramerange": True,
                },
            ),
        ],
    },
}
