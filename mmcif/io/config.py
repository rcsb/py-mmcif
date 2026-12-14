##
# File: config.py
# Date: 06-Jul-2026
#
# Configuration settings, primarily for BinaryCifWriter.py encoding behavior.
#
##

from contextlib import contextmanager
from dataclasses import dataclass
from types import MappingProxyType
from typing import Optional, List


MISSING_VALUE_TOKENS = frozenset({".", "?"})  # List of sentinels

FORCED_STRING_ITEMS = frozenset({
    "_audit_conform.dict_version",
    "_audit_conform.dict_location",
    "_audit_conform.dict_name",
    "_atom_site.group_PDB",
    "_atom_site.type_symbol",
    "_atom_site.label_atom_id",
    "_atom_site.label_comp_id",
    "_atom_site.label_asym_id",
    "_atom_site.auth_comp_id",
    "_atom_site.auth_asym_id",
    "_atom_site.auth_atom_id",
})

FORCED_INTEGER_ITEMS = frozenset({
    "_atom_site.id",
    "_atom_site.auth_seq_id",
    "_atom_site_anisotrop.id",
    "_atom_site.label_seq_id",
    "_atom_site.pdbx_PDB_model_num",
    "_pdbx_struct_mod_residue.auth_seq_id",
    "_struct_conf.beg_auth_seq_id",
    "_struct_conf.end_auth_seq_id",
    "_struct_conn.ptnr1_auth_seq_id",
    "_struct_conn.ptnr2_auth_seq_id",
    "_struct_sheet_range.beg_auth_seq_id",
    "_struct_sheet_range.end_auth_seq_id",
})

SUPPORTED_ENCODERS = frozenset({"FixedPoint", "Delta", "RunLength", "IntegerPacking", "ByteArray"})
DEFAULT_INTEGER_CHAIN = ["Delta", "RunLength", "IntegerPacking", "ByteArray"]
MASK_ENCODING_CHAIN = ["RunLength", "ByteArray"]
FLOAT_BYTE_ARRAY_FALLBACK_CHAIN = ["ByteArray"]
DEFAULT_FIXED_POINT_INTEGER_CHAIN = ["Delta", "RunLength", "IntegerPacking", "ByteArray"]
FIXED_POINT_CANDIDATE_INTEGER_CHAINS = [
    ["IntegerPacking", "ByteArray"],
    ["RunLength", "IntegerPacking", "ByteArray"],
    ["Delta", "IntegerPacking", "ByteArray"],
    ["Delta", "RunLength", "IntegerPacking", "ByteArray"],
]


# Cartesian coordinate items. They are stored with DEFAULT_COORDINATE_DECIMAL_PLACES
# decimal places (FixedPoint factor 1000) unless config.COORDINATE_DECIMAL_PLACES
# (or BinaryCifWriter(coordinateDecimalPlaces=n)) sets another precision.
# DEFAULT_COORDINATE_DECIMAL_PLACES is only read at import: changing it later has no effect.
DEFAULT_COORDINATE_DECIMAL_PLACES = 3
COORDINATE_INTEGER_CHAIN = ("Delta", "IntegerPacking", "ByteArray")
CARTESIAN_COORDINATE_ITEMS = (
    # PDB / standard model coordinates
    "_atom_site.Cartn_x",
    "_atom_site.Cartn_y",
    "_atom_site.Cartn_z",
    # PDBx/mmCIF chemical component coordinates
    "_chem_comp_atom.model_Cartn_x",
    "_chem_comp_atom.model_Cartn_y",
    "_chem_comp_atom.model_Cartn_z",
    "_chem_comp_atom.pdbx_model_Cartn_x_ideal",
    "_chem_comp_atom.pdbx_model_Cartn_y_ideal",
    "_chem_comp_atom.pdbx_model_Cartn_z_ideal",
    # PDBx/mmCIF phasing-site coordinates
    "_phasing_MIR_der_site.Cartn_x",
    "_phasing_MIR_der_site.Cartn_y",
    "_phasing_MIR_der_site.Cartn_z",
    "_pdbx_phasing_MAD_set_site.Cartn_x",
    "_pdbx_phasing_MAD_set_site.Cartn_y",
    "_pdbx_phasing_MAD_set_site.Cartn_z",
    # PDBx/mmCIF solvent atom-site mapping coordinates
    "_pdbx_solvent_atom_site_mapping.Cartn_x",
    "_pdbx_solvent_atom_site_mapping.Cartn_y",
    "_pdbx_solvent_atom_site_mapping.Cartn_z",
    "_pdbx_solvent_atom_site_mapping.pre_Cartn_x",
    "_pdbx_solvent_atom_site_mapping.pre_Cartn_y",
    "_pdbx_solvent_atom_site_mapping.pre_Cartn_z",
    # ModelCIF / CSM template coordinates
    "_ma_template_coord.Cartn_x",
    "_ma_template_coord.Cartn_y",
    "_ma_template_coord.Cartn_z",
    # IHM coordinates
    "_ihm_starting_model_coord.Cartn_x",
    "_ihm_starting_model_coord.Cartn_y",
    "_ihm_starting_model_coord.Cartn_z",
    "_ihm_sphere_obj_site.Cartn_x",
    "_ihm_sphere_obj_site.Cartn_y",
    "_ihm_sphere_obj_site.Cartn_z",
    "_ihm_gaussian_obj_site.mean_Cartn_x",
    "_ihm_gaussian_obj_site.mean_Cartn_y",
    "_ihm_gaussian_obj_site.mean_Cartn_z",
    "_ihm_gaussian_obj_ensemble.mean_Cartn_x",
    "_ihm_gaussian_obj_ensemble.mean_Cartn_y",
    "_ihm_gaussian_obj_ensemble.mean_Cartn_z",
    "_ihm_pseudo_site.Cartn_x",
    "_ihm_pseudo_site.Cartn_y",
    "_ihm_pseudo_site.Cartn_z",
    # FLR / FPS coordinates
    "_flr_FPS_mean_probe_position.mpp_xcoord",
    "_flr_FPS_mean_probe_position.mpp_ycoord",
    "_flr_FPS_mean_probe_position.mpp_zcoord",
    "_flr_FPS_MPP_atom_position.xcoord",
    "_flr_FPS_MPP_atom_position.ycoord",
    "_flr_FPS_MPP_atom_position.zcoord",
)

# Atomic displacement items. They keep their own precision from
# BinaryCifEncodingConfig.FLOAT_ITEM_CONFIGS (U matrix: 4 decimal places; B_iso_or_equiv
# items: detected from the data); config.COORDINATE_DECIMAL_PLACES = n only caps it at n
# decimal places, so values are never padded with extra decimal places.
ATOMIC_DISPLACEMENT_ITEMS = (
    "_atom_site.B_iso_or_equiv",
    "_atom_site_anisotrop.U[1][1]",
    "_atom_site_anisotrop.U[1][2]",
    "_atom_site_anisotrop.U[1][3]",
    "_atom_site_anisotrop.U[2][2]",
    "_atom_site_anisotrop.U[2][3]",
    "_atom_site_anisotrop.U[3][3]",
    "_ihm_starting_model_coord.B_iso_or_equiv",
)

# Items whose precision is set by config.COORDINATE_DECIMAL_PLACES (or, for one writer,
# BinaryCifWriter(coordinateDecimalPlaces=n)): when n is given, Cartesian coordinates are
# stored with n decimal places (FixedPoint factor 10**n), and atomic displacement items
# with at most n (factor min(own factor, 10**n)).
COORDINATE_ITEMS = CARTESIAN_COORDINATE_ITEMS + ATOMIC_DISPLACEMENT_ITEMS


def check_coordinate_decimal_places(value, name="coordinateDecimalPlaces"):
    """Raise ValueError unless value is None or a non-negative integer."""
    if value is None:
        return
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("%s must be None or a non-negative integer, got %r" % (name, value))


def _check_bool(value, name):
    if not isinstance(value, bool):
        raise TypeError("%s must be a bool, got %r" % (name, value))


def _check_non_negative_int(value, name):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("%s must be a non-negative integer, got %r" % (name, value))


def _check_positive_number(value, name):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not value > 0:
        raise ValueError("%s must be a positive number, got %r" % (name, value))


@dataclass(frozen=True)
class TypeDetectionConfig:
    """Immutable schema-less type-detection policy."""

    force_small_float_as_string: bool = False
    min_rows_to_classify_as_float: int = 3

    def __post_init__(self):
        if not isinstance(self.min_rows_to_classify_as_float, int) or isinstance(self.min_rows_to_classify_as_float, bool):
            raise TypeError("min_rows_to_classify_as_float must be an integer")
        if self.min_rows_to_classify_as_float < 1:
            raise ValueError("min_rows_to_classify_as_float must be positive")


# If True, a column that would otherwise classify as "float" is forced to
# "str" when it has fewer than MIN_ROWS_TO_CLASSIFY_AS_FLOAT present
# non-sentinel values.
#
# Keep disabled by default. Enabling this may increase BCIF file size by
# up to 7%.
FORCE_SMALL_FLOAT_AS_STRING = False
MIN_ROWS_TO_CLASSIFY_AS_FLOAT = 3
TYPE_DETECTION_CONFIG = TypeDetectionConfig(
    force_small_float_as_string=FORCE_SMALL_FLOAT_AS_STRING,
    min_rows_to_classify_as_float=MIN_ROWS_TO_CLASSIFY_AS_FLOAT,
)


@dataclass(frozen=True)
class FloatEncodingConfig:
    """FixedPoint factor and immutable post-FixedPoint integer chain.

    Attributes:
        factor (int or None): FixedPoint scaling factor.
            - Provided as None -> no fixed factor; the caller is expected to
              auto-detect a safe factor from the column's data (used below
              for a handful of high-volume items that need this).
            - Provided as an int -> always use that fixed factor.
        integer_chain (list or None): the integer encoder chain for this item,
            following FixedPoint conversion, e.g. ["Delta", "IntegerPacking", "ByteArray"].
            Note that ("FixedPoint", factor) is preprended by BinaryCifWriter.
    """

    factor: Optional[int]
    integer_chain: List[str]


class BinaryCifEncodingConfig:
    """Container for all BinaryCifWriter float-encoding configuration.

    The options below (the UPPER_CASE names in _OPTION_CHECKS) can be changed at
    runtime on the shared instance, mmcif.io.config.config (also BCIF_CONFIG).
    BinaryCifWriter reads them when it encodes, so a change applies to every
    BCIF file written afterwards in this process, including through
    IoAdapterPy and packages that use it (e.g. rcsb.utils.io):

        from mmcif.io.config import config
        config.COORDINATE_DECIMAL_PLACES = 2

    Values are checked when set. config.reset() restores the defaults, and
    config.override(...) sets options for a with block only. The settings are
    process-wide and not thread-local: don't use different values in threads
    that write at the same time. Worker processes started with "spawn" don't
    inherit them, so set them in the worker as well.
    """

    # -----------------------------------------------------------------------
    # Global float-encoding switches
    # -----------------------------------------------------------------------

    # True:  when no safe FixedPoint factor is found (general/undetected
    #        items only) and a column contains values with 5 or more decimal
    #        places, encode it as StringArrayMasked.
    # False: those high-precision fallback columns use float ByteArray
    #        instead.
    # NOTE: If set to True, the 'testSerialize' test will need to be updated.
    USE_STRING_FLOAT_FALLBACK = False
    STRING_FALLBACK_MIN_DECIMAL_PLACES = 5

    # True:  for general float items with a safe FixedPoint factor, compare all
    #        four supported integer encoding chains and use the smallest output.
    # False: use FixedPoint -> Delta -> RunLength -> IntegerPacking ->
    #        ByteArray directly without comparing alternative chains.
    COMPARE_ALL_FIXED_POINT_CHAINS = True

    # Used for general floats and configured floats whose factor is None
    # when scanning the column for the smallest safe factor.
    MAX_FIXED_POINT_DECIMAL_PLACES = 4
    FIXED_POINT_TOLERANCE = 1.0e-6

    # Decimal places for the items in COORDINATE_ITEMS: Cartesian coordinates are
    # stored with FixedPoint factor 10**n; B_iso_or_equiv items and the anisotropic
    # U matrix with at most n (their own factor when that is smaller, so they are
    # never padded). None: each item keeps its own precision from FLOAT_ITEM_CONFIGS
    # (3 decimal places for coordinates, 4 for U, B detected from the data).
    # A value below the input precision is lossy and nothing in the file records it:
    # meant for computed/predicted models, not archive entries.
    # BinaryCifWriter(coordinateDecimalPlaces=n) overrides it for one writer.
    COORDINATE_DECIMAL_PLACES = None

    # Options that can be set at runtime, with the check each new value must pass.
    _OPTION_CHECKS = MappingProxyType({
        "USE_STRING_FLOAT_FALLBACK": _check_bool,
        "STRING_FALLBACK_MIN_DECIMAL_PLACES": _check_non_negative_int,
        "COMPARE_ALL_FIXED_POINT_CHAINS": _check_bool,
        "MAX_FIXED_POINT_DECIMAL_PLACES": _check_non_negative_int,
        "FIXED_POINT_TOLERANCE": _check_positive_number,
        "COORDINATE_DECIMAL_PLACES": check_coordinate_decimal_places,
    })

    # -----------------------------------------------------------------------
    # Float item configuration
    # -----------------------------------------------------------------------
    # Keys are canonical mmCIF item names. Membership implies forced float
    # typing. Each configuration contains a FixedPoint factor and the immutable
    # integer encoding chain applied after FixedPoint.
    #
    # BinaryCifWriter always prepends ("FixedPoint", factor) to the configured
    # integer chain. If factor is an integer, that value is used. If factor=None,
    # the writer first detects a safe factor from the column data.
    FLOAT_ITEM_CONFIGS = MappingProxyType({

        # ---- Cartesian coordinates (CARTESIAN_COORDINATE_ITEMS): factor 10**DEFAULT_COORDINATE_DECIMAL_PLACES ----
        # config.COORDINATE_DECIMAL_PLACES = n uses factor 10**n for these items instead.
        **{
            item_name: FloatEncodingConfig(10**DEFAULT_COORDINATE_DECIMAL_PLACES, list(COORDINATE_INTEGER_CHAIN))
            for item_name in CARTESIAN_COORDINATE_ITEMS
        },

        # ---- Anisotropic displacement U matrix: factor 10000, FixedPoint -> Delta -> IntegerPacking -> ByteArray ----
        # In ATOMIC_DISPLACEMENT_ITEMS: config.COORDINATE_DECIMAL_PLACES = n caps the factor at 10**n.
        "_atom_site_anisotrop.U[1][1]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),
        "_atom_site_anisotrop.U[1][2]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),
        "_atom_site_anisotrop.U[1][3]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),
        "_atom_site_anisotrop.U[2][2]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),
        "_atom_site_anisotrop.U[2][3]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),
        "_atom_site_anisotrop.U[3][3]": FloatEncodingConfig(10000, ["Delta", "IntegerPacking", "ByteArray"]),

        # ---- IHM sphere object radius: factor 1000, no Delta/RunLength ----
        "_ihm_sphere_obj_site.object_radius": FloatEncodingConfig(1000, ["IntegerPacking", "ByteArray"]),

        # ---- High-volume float items: factor auto-detected from data, RunLength chain ----
        # NOTE: Setting factor=None means the caller is expected to auto-detect a safe factor from the column's data,
        #       and prepend the "FixedPoint" step to the encoder list with that factor.
        "_atom_site.occupancy": FloatEncodingConfig(None, ["RunLength", "IntegerPacking", "ByteArray"]),

        # In ATOMIC_DISPLACEMENT_ITEMS: config.COORDINATE_DECIMAL_PLACES = n caps the factor at 10**n.
        "_atom_site.B_iso_or_equiv": FloatEncodingConfig(None, ["RunLength", "IntegerPacking", "ByteArray"]),
        "_ihm_sphere_obj_site.rmsf": FloatEncodingConfig(None, ["RunLength", "IntegerPacking", "ByteArray"]),

        # In ATOMIC_DISPLACEMENT_ITEMS: config.COORDINATE_DECIMAL_PLACES = n caps the factor at 10**n.
        "_ihm_starting_model_coord.B_iso_or_equiv": FloatEncodingConfig(None, ["RunLength", "IntegerPacking", "ByteArray"]),
    })

    # -----------------------------------------------------------------------
    # Accessors
    # -----------------------------------------------------------------------

    @classmethod
    def get_float_item_config(cls, itemName):
        """Return the FloatEncodingConfig for itemName, or None if it is not configured.

        Args:
            itemName (str): full item name, e.g. "_atom_site.Cartn_x"

        Returns:
            FloatEncodingConfig or None
        """
        return cls.FLOAT_ITEM_CONFIGS.get(itemName)

    # -----------------------------------------------------------------------
    # Runtime overrides
    # -----------------------------------------------------------------------

    def __setattr__(self, name, value):
        """Set an option, checking its name and value.

        Raises:
            AttributeError: name is not a settable option (e.g. a typo, or FLOAT_ITEM_CONFIGS)
            TypeError, ValueError: value has the wrong type or is out of range
        """
        check = self._OPTION_CHECKS.get(name)
        if check is None:
            raise AttributeError(
                "'%s' is not a settable BinaryCIF encoding option; settable options: %s" % (name, ", ".join(self._OPTION_CHECKS))
            )
        check(value, name)
        super().__setattr__(name, value)

    def __delattr__(self, name):
        raise AttributeError("use reset() to restore option defaults")

    def reset(self, *names):
        """Restore the named options (all options if none are named) to their defaults."""
        for name in names:
            if name not in self._OPTION_CHECKS:
                raise AttributeError("'%s' is not a settable BinaryCIF encoding option" % name)
        for name in names or list(self._OPTION_CHECKS):
            self.__dict__.pop(name, None)

    @contextmanager
    def override(self, **options):
        """Set options for the duration of a with block, then restore their previous values.

        Example:
            with config.override(COORDINATE_DECIMAL_PLACES=2):
                writer.serialize(filePath, containerList)
        """
        saved = {name: self.__dict__[name] for name in options if name in self.__dict__}
        try:
            for name, value in options.items():
                setattr(self, name, value)
            yield self
        finally:
            for name in options:
                if name in saved:
                    self.__dict__[name] = saved[name]
                else:
                    self.__dict__.pop(name, None)


FORCED_FLOAT_ITEMS = BinaryCifEncodingConfig.FLOAT_ITEM_CONFIGS


def get_forced_type(item_name):
    """Return a configured writer type for a canonical item name, if any."""
    if item_name in FORCED_STRING_ITEMS:
        return "string"
    if item_name in FORCED_INTEGER_ITEMS:
        return "integer"
    if item_name in FORCED_FLOAT_ITEMS:
        return "float"
    return None


def validate_binary_cif_config():
    """Raise ValueError for contradictory or unsupported BinaryCIF policy."""
    errors = []
    if FORCED_STRING_ITEMS & FORCED_INTEGER_ITEMS:
        errors.append("items cannot be both forced string and forced integer")
    if FORCED_STRING_ITEMS & set(FORCED_FLOAT_ITEMS):
        errors.append("forced string items cannot have float configurations")
    if FORCED_INTEGER_ITEMS & set(FORCED_FLOAT_ITEMS):
        errors.append("forced integer items cannot have float configurations")

    reusable_chains = FIXED_POINT_CANDIDATE_INTEGER_CHAINS + [
        DEFAULT_FIXED_POINT_INTEGER_CHAIN,
        DEFAULT_INTEGER_CHAIN,
        FLOAT_BYTE_ARRAY_FALLBACK_CHAIN,
        MASK_ENCODING_CHAIN,
    ]
    for chain in reusable_chains:
        unsupported = set(chain) - SUPPORTED_ENCODERS
        if unsupported:
            errors.append("unsupported encoders: %s" % sorted(unsupported))

    for item_name, item_config in FORCED_FLOAT_ITEMS.items():
        if item_config.factor is not None and (
            not isinstance(item_config.factor, int)
            or isinstance(item_config.factor, bool)
            or item_config.factor <= 0
        ):
            errors.append("%s has an invalid FixedPoint factor" % item_name)
        unsupported = set(item_config.integer_chain) - SUPPORTED_ENCODERS
        if unsupported:
            errors.append("%s has unsupported encoders: %s" % (item_name, sorted(unsupported)))

    for item_name in COORDINATE_ITEMS:
        if item_name not in FORCED_FLOAT_ITEMS:
            errors.append("%s is in COORDINATE_ITEMS but has no float configuration" % item_name)

    if errors:
        raise ValueError("; ".join(errors))
    return True


# The shared, runtime-settable encoding configuration (see BinaryCifEncodingConfig).
config = BCIF_CONFIG = BinaryCifEncodingConfig()

validate_binary_cif_config()
