import unittest

from irc_app.RobotProgram.Command.JointToCart import JointToCart
from irc_app.rpc import robotcontrolapp_pb2


class CommandJointToCartTest(unittest.TestCase):
    def testConstructor(self):
        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())
        self.assertEqual(0, cmd.GetX())
        self.assertEqual(0, cmd.GetY())
        self.assertEqual(0, cmd.GetZ())
        self.assertEqual(0, cmd.GetA())
        self.assertEqual(0, cmd.GetB())
        self.assertEqual(0, cmd.GetC())
        self.assertEqual(0, cmd.GetE1())
        self.assertEqual(0, cmd.GetE2())
        self.assertEqual(0, cmd.GetE3())
        self.assertEqual(40, cmd.GetVelocity())
        self.assertEqual(40, cmd.GetAcceleration())
        self.assertEqual(0, cmd.GetSmoothing())
        self.assertEqual("false", cmd.GetAbortCondition())

        self.assertTrue(cmd.GetCmdParameters().HasField("joint_to_cart"))
        self.assertFalse(
            cmd.GetCmdParameters().joint_to_cart.HasField("target_pos_variable")
        )
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0]
        )
        self.assertEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1]
        )
        self.assertEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2]
        )
        self.assertEqual(40, cmd.GetCmdParameters().joint_to_cart.velocity_percent)
        self.assertEqual(40, cmd.GetCmdParameters().joint_to_cart.acceleration_percent)
        self.assertEqual(0, cmd.GetCmdParameters().joint_to_cart.smoothing_percent)
        self.assertEqual("false", cmd.GetCmdParameters().joint_to_cart.abort_condition)

    def testSetVariable1(self):
        varName = ""

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(
            varName, cmd.GetCmdParameters().joint_to_cart.target_pos_variable
        )

    def testSetVariable2(self):
        varName = "Foo"

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(
            varName, cmd.GetCmdParameters().joint_to_cart.target_pos_variable
        )

    def testSetX(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetX(), 1)

        cmd.SetX(val)
        self.assertAlmostEqual(val, cmd.GetX(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetXVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetX(), 1)

        cmd.SetX(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetX(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetY(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetY(), 1)

        cmd.SetY(val)
        self.assertAlmostEqual(val, cmd.GetY(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetYVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetY(), 1)

        cmd.SetY(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetY(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetZ(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetZ(), 1)

        cmd.SetZ(val)
        self.assertAlmostEqual(val, cmd.GetZ(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetZVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetZ(), 1)

        cmd.SetZ(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetZ(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetA(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA())

        cmd.SetA(val)
        self.assertAlmostEqual(val, cmd.GetA(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetAVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA(), 1)

        cmd.SetA(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetB(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetB(), 1)

        cmd.SetB(val)
        self.assertAlmostEqual(val, cmd.GetB(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetBVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetB(), 1)

        cmd.SetB(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetB(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetC(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual(0, cmd.GetC())

        cmd.SetC(val)
        self.assertAlmostEqual(val, cmd.GetC(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetCVariable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetC(), 1)

        cmd.SetC(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetC(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE1(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 1)

        cmd.SetE1(val)
        self.assertAlmostEqual(val, cmd.GetE1(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE1Variable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 1)

        cmd.SetE1(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE1(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE2(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 1)

        cmd.SetE2(val)
        self.assertAlmostEqual(val, cmd.GetE2(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE2Variable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 1)

        cmd.SetE2(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE2(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE3(self):
        val = 123.45

        cmd = JointToCart()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 1)

        cmd.SetE3(val)
        self.assertAlmostEqual(val, cmd.GetE3(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetE3Variable(self):
        # From variable position
        val = 123.45

        cmd = JointToCart()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 1)

        cmd.SetE3(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint_to_cart.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE3(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint_to_cart.target_c, 1)
        self.assertEqual(
            3, len(cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints)
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.target_pos_ext_joints[2], 1
        )

    def testSetVelocity1(self):
        val = 12.3
        cmd = JointToCart()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.velocity_percent, 1
        )

    def testSetVelocity2(self):
        val = -12.3
        cmd = JointToCart()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.velocity_percent, 1
        )

    def testSetAcceleration1(self):
        val = 12.3
        cmd = JointToCart()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.acceleration_percent, 1
        )

    def testSetAcceleration2(self):
        val = -12.3
        cmd = JointToCart()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.acceleration_percent, 1
        )

    def testSetSmoothing1(self):
        val = 12.3
        cmd = JointToCart()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.smoothing_percent, 1
        )

    def testSetSmoothing2(self):
        val = -12.3
        cmd = JointToCart()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint_to_cart.smoothing_percent, 1
        )

    def testSetAbortCondition1(self):
        cond = "DIn21"
        cmd = JointToCart()
        cmd.SetAbortCondition(cond)
        self.assertAlmostEqual(cond, cmd.GetAbortCondition(), 1)
        self.assertAlmostEqual(
            cond, cmd.GetCmdParameters().joint_to_cart.abort_condition, 1
        )

    def testSetAbortCondition2(self):
        cond = ""
        cmd = JointToCart()
        cmd.SetAbortCondition(cond)
        self.assertAlmostEqual(cond, cmd.GetAbortCondition(), 1)
        self.assertAlmostEqual(
            cond, cmd.GetCmdParameters().joint_to_cart.abort_condition, 1
        )
