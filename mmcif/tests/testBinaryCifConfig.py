##
# File: testBinaryCifConfig.py
#
# Invariants for centralized BinaryCIF policy and reusable encoding chains.
##

import unittest

from mmcif.io.config import (
    ATOMIC_DISPLACEMENT_ITEMS,
    CARTESIAN_COORDINATE_ITEMS,
    COORDINATE_ITEMS,
    DEFAULT_COORDINATE_DECIMAL_PLACES,
    DEFAULT_FIXED_POINT_INTEGER_CHAIN,
    DEFAULT_INTEGER_CHAIN,
    FIXED_POINT_CANDIDATE_INTEGER_CHAINS,
    FLOAT_BYTE_ARRAY_FALLBACK_CHAIN,
    FORCED_FLOAT_ITEMS,
    FORCED_INTEGER_ITEMS,
    FORCED_STRING_ITEMS,
    MASK_ENCODING_CHAIN,
    MISSING_VALUE_TOKENS,
    SUPPORTED_ENCODERS,
    TYPE_DETECTION_CONFIG,
    BCIF_CONFIG,
    BinaryCifEncodingConfig,
    config,
    get_forced_type,
    validate_binary_cif_config,
)


class BinaryCifConfigTests(unittest.TestCase):
    def testItemPoliciesDoNotConflict(self):
        self.assertFalse(FORCED_STRING_ITEMS & FORCED_INTEGER_ITEMS)
        self.assertFalse(FORCED_STRING_ITEMS & set(FORCED_FLOAT_ITEMS))
        self.assertFalse(FORCED_INTEGER_ITEMS & set(FORCED_FLOAT_ITEMS))

    def testEveryFloatConfigForcesFloatType(self):
        for item_name in FORCED_FLOAT_ITEMS:
            with self.subTest(item_name=item_name):
                self.assertEqual(get_forced_type(item_name), "float")

    def testCoordinateItemsUseDefaultPrecision(self):
        self.assertIn("_atom_site.Cartn_x", CARTESIAN_COORDINATE_ITEMS)
        self.assertEqual(DEFAULT_COORDINATE_DECIMAL_PLACES, 3)
        for item_name in CARTESIAN_COORDINATE_ITEMS:
            with self.subTest(item_name=item_name):
                self.assertEqual(FORCED_FLOAT_ITEMS[item_name].factor, 1000)
                self.assertEqual(FORCED_FLOAT_ITEMS[item_name].integer_chain, ["Delta", "IntegerPacking", "ByteArray"])

    def testCoordinateItemsIncludeAtomicDisplacementItems(self):
        self.assertEqual(COORDINATE_ITEMS, CARTESIAN_COORDINATE_ITEMS + ATOMIC_DISPLACEMENT_ITEMS)
        self.assertIn("_atom_site.B_iso_or_equiv", ATOMIC_DISPLACEMENT_ITEMS)
        self.assertIn("_ihm_starting_model_coord.B_iso_or_equiv", ATOMIC_DISPLACEMENT_ITEMS)
        self.assertIn("_atom_site_anisotrop.U[1][1]", ATOMIC_DISPLACEMENT_ITEMS)
        # Without coordinateDecimalPlaces these keep their own configured precision
        self.assertIsNone(FORCED_FLOAT_ITEMS["_atom_site.B_iso_or_equiv"].factor)
        self.assertEqual(FORCED_FLOAT_ITEMS["_atom_site_anisotrop.U[1][1]"].factor, 10000)
        for item_name in COORDINATE_ITEMS:
            with self.subTest(item_name=item_name):
                self.assertIn(item_name, FORCED_FLOAT_ITEMS)

    def testEncoderNamesAndFactorsAreValid(self):
        chains = list(FIXED_POINT_CANDIDATE_INTEGER_CHAINS) + [
            DEFAULT_FIXED_POINT_INTEGER_CHAIN,
            DEFAULT_INTEGER_CHAIN,
            FLOAT_BYTE_ARRAY_FALLBACK_CHAIN,
            MASK_ENCODING_CHAIN,
        ]
        for chain in chains:
            self.assertIsInstance(chain, list)
            self.assertTrue(set(chain) <= SUPPORTED_ENCODERS)

        for item_name, item_config in FORCED_FLOAT_ITEMS.items():
            with self.subTest(item_name=item_name):
                self.assertIsInstance(item_config.integer_chain, list)
                self.assertTrue(set(item_config.integer_chain) <= SUPPORTED_ENCODERS)
                if item_config.factor is not None:
                    self.assertIsInstance(item_config.factor, int)
                    self.assertGreater(item_config.factor, 0)

    def testReusableConfigurationIsImmutable(self):
        self.assertIsInstance(MISSING_VALUE_TOKENS, frozenset)
        self.assertIsInstance(FORCED_STRING_ITEMS, frozenset)
        self.assertIsInstance(FORCED_INTEGER_ITEMS, frozenset)
        self.assertIsInstance(FIXED_POINT_CANDIDATE_INTEGER_CHAINS, list)
        with self.assertRaises(TypeError):
            FORCED_FLOAT_ITEMS["_test.value"] = object()

    def testForcedTypeLookup(self):
        self.assertEqual(get_forced_type("_audit_conform.dict_version"), "string")
        self.assertEqual(get_forced_type("_atom_site.id"), "integer")
        self.assertIsNone(get_forced_type("_task1_test.unconfigured"))

    def testDefaultTypeDetectionPolicy(self):
        self.assertFalse(TYPE_DETECTION_CONFIG.force_small_float_as_string)
        self.assertEqual(TYPE_DETECTION_CONFIG.min_rows_to_classify_as_float, 3)

    def testValidationHelperAcceptsDefaultConfiguration(self):
        self.assertTrue(validate_binary_cif_config())


class BinaryCifRuntimeConfigTests(unittest.TestCase):
    def tearDown(self):
        config.reset()

    def testSharedInstanceAndDefaults(self):
        self.assertIs(config, BCIF_CONFIG)
        self.assertIsNone(config.COORDINATE_DECIMAL_PLACES)
        self.assertFalse(config.USE_STRING_FLOAT_FALLBACK)

    def testSetValidOptions(self):
        config.COORDINATE_DECIMAL_PLACES = 2
        config.COMPARE_ALL_FIXED_POINT_CHAINS = False
        config.FIXED_POINT_TOLERANCE = 1.0e-5
        self.assertEqual(config.COORDINATE_DECIMAL_PLACES, 2)
        self.assertFalse(config.COMPARE_ALL_FIXED_POINT_CHAINS)
        self.assertEqual(config.FIXED_POINT_TOLERANCE, 1.0e-5)
        # The class defaults are untouched
        self.assertIsNone(BinaryCifEncodingConfig.COORDINATE_DECIMAL_PLACES)
        self.assertTrue(BinaryCifEncodingConfig.COMPARE_ALL_FIXED_POINT_CHAINS)
        config.COORDINATE_DECIMAL_PLACES = None
        self.assertIsNone(config.COORDINATE_DECIMAL_PLACES)

    def testRejectsUnknownAndReadOnlyNames(self):
        for name in ("COORDINATE_DECIMAL_PLACE", "DEFAULT_COORDINATE_DECIMAL_PLACES", "FLOAT_ITEM_CONFIGS", "_OPTION_CHECKS"):
            with self.subTest(name=name):
                with self.assertRaises(AttributeError):
                    setattr(config, name, 2)
        with self.assertRaises(AttributeError):
            del config.COORDINATE_DECIMAL_PLACES

    def testRejectsInvalidValues(self):
        cases = [
            ("COORDINATE_DECIMAL_PLACES", -1),
            ("COORDINATE_DECIMAL_PLACES", 1.5),
            ("COORDINATE_DECIMAL_PLACES", True),
            ("COORDINATE_DECIMAL_PLACES", "2"),
            ("USE_STRING_FLOAT_FALLBACK", 1),
            ("MAX_FIXED_POINT_DECIMAL_PLACES", -1),
            ("FIXED_POINT_TOLERANCE", 0),
        ]
        for name, value in cases:
            with self.subTest(name=name, value=value):
                with self.assertRaises((TypeError, ValueError)):
                    setattr(config, name, value)
                self.assertEqual(getattr(config, name), getattr(BinaryCifEncodingConfig, name))

    def testReset(self):
        config.COORDINATE_DECIMAL_PLACES = 2
        config.USE_STRING_FLOAT_FALLBACK = True
        config.reset("COORDINATE_DECIMAL_PLACES")
        self.assertIsNone(config.COORDINATE_DECIMAL_PLACES)
        self.assertTrue(config.USE_STRING_FLOAT_FALLBACK)
        config.reset()
        self.assertFalse(config.USE_STRING_FLOAT_FALLBACK)
        with self.assertRaises(AttributeError):
            config.reset("NOT_AN_OPTION")

    def testOverrideRestoresPreviousValues(self):
        config.COORDINATE_DECIMAL_PLACES = 1
        with config.override(COORDINATE_DECIMAL_PLACES=2, USE_STRING_FLOAT_FALLBACK=True):
            self.assertEqual(config.COORDINATE_DECIMAL_PLACES, 2)
            self.assertTrue(config.USE_STRING_FLOAT_FALLBACK)
        self.assertEqual(config.COORDINATE_DECIMAL_PLACES, 1)
        self.assertFalse(config.USE_STRING_FLOAT_FALLBACK)
        self.assertNotIn("USE_STRING_FLOAT_FALLBACK", vars(config))

    def testOverrideRestoresOnError(self):
        with self.assertRaises(ValueError):
            with config.override(COORDINATE_DECIMAL_PLACES=2, MAX_FIXED_POINT_DECIMAL_PLACES=-1):
                pass
        self.assertIsNone(config.COORDINATE_DECIMAL_PLACES)
        with self.assertRaises(RuntimeError):
            with config.override(COORDINATE_DECIMAL_PLACES=2):
                raise RuntimeError("boom")
        self.assertIsNone(config.COORDINATE_DECIMAL_PLACES)


if __name__ == "__main__":
    unittest.main()
